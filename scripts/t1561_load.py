"""T1561 loader for herbal B pages of the ZL transliteration."""
import hashlib
import re
import statistics
from pathlib import Path

IVTFF = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
SHA = "bf5b6d4a"
ANCHORS = {"pages": 32, "lines": 377, "glyphs": 15105, "o_mean": ".1205", "o_sd": ".0220",
           "a_mean": ".0946", "a_sd": ".0290"}
PRIMARY = {"brace": "keep", "comma": "split", "q": "glyph", "ent": "glyph", "glyphs": "bench"}

HEADER = re.compile(r"^<(f[^.>]+)>\s*<!(.*)>")
LOCUS = re.compile(r"^<(f[^.>]+)\.[^,>]+,.([A-Za-z])[^>]*>\s*(.*)$")
BENCH = re.compile(r"ckh|cth|cph|cfh|ch|sh|@\d+;|.")
PLAIN = re.compile(r"@\d+;|.")


def raw_pages():
    data = IVTFF.read_bytes()
    assert hashlib.sha256(data).hexdigest().startswith(SHA)
    pages, order = {}, []
    for line in data.decode("latin-1").splitlines():
        m = HEADER.match(line)
        if m:
            meta = dict(re.findall(r"\$(\w)=(\S+)", m.group(2)))
            if meta.get("I") == "H" and meta.get("L") == "B" and meta.get("H") in ("2", "3", "5"):
                pages[m.group(1)] = {"name": m.group(1), "hand": meta["H"], "quire": meta.get("Q"),
                                     "lines": []}
                order.append(m.group(1))
            continue
        m = LOCUS.match(line)
        if m and m.group(1) in pages and m.group(2) == "P":
            pages[m.group(1)]["lines"].append(m.group(3))
    return [pages[n] for n in order]


def words(text, conv):
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"<->|<~>", ".", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    if conv["brace"] == "keep":
        text = text.replace("{", "").replace("}", "")
    else:
        text = re.sub(r"\{[^}]*\}", "", text)
    text = text.replace("'", "").replace(" ", "")
    text = text.replace(",", "." if conv["comma"] == "split" else "")
    pattern = BENCH if conv["glyphs"] == "bench" else PLAIN
    out = []
    for word in text.split("."):
        if conv["q"] == "dropword" and "?" in word:
            continue
        if conv["q"] == "dropchar":
            word = word.replace("?", "")
        glyphs = pattern.findall(word)
        if conv["ent"] == "drop":
            glyphs = [g for g in glyphs if not g.startswith("@")]
        if glyphs:
            out.append(glyphs)
    return out


def load(conv=PRIMARY):
    pages = []
    for page in raw_pages():
        lines = []
        for text in page["lines"]:
            w = words(text, conv)
            if w:
                lines.append({"words": w, "first": "<%>" in text, "end": "<$>" in text})
        if lines:
            pages.append({**page, "lines": lines})
    return pages


def fmt(x):
    return f"{x:.4f}".lstrip("0")


def anchors(pages):
    counts = [sum(len(w) for ln in p["lines"] for w in ln["words"]) for p in pages]
    out = {"pages": len(pages), "lines": sum(len(p["lines"]) for p in pages), "glyphs": sum(counts)}
    for g in "oa":
        rates = [sum(w.count(g) for ln in p["lines"] for w in ln["words"]) / n
                 for p, n in zip(pages, counts)]
        out[g + "_mean"] = fmt(statistics.mean(rates))
        out[g + "_sd"] = fmt(statistics.stdev(rates))
    return out
