"""Recount of page-to-page novelty bursts. Usage: t1363_recount.py DATA_DIR OUT_DIR"""
import csv
import html
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from statistics import median

# False is the plan's reading of an unstated step, True the reviewed code's.
STEPS = {
    "letters_only": ("Voynich tokens with ? @ or apostrophe", "kept", "dropped"),
    "gap_joins": ("<~> inside a ZL line", "separates words", "joins them"),
    "short_in_history": ("Pages under 50 tokens", "outside first-use history", "inside it"),
    "uncentred_mad": ("MAD of residuals", "median |r - median r|", "median |r|"),
    "uv_ij": ("Latin j and v", "kept", "folded to i and u"),
    "ascii_words": ("Latin word", "run of letters", "run of a-z"),
    "regex_tags": ("Pliny XML tags", "XML parse; tags add no space", "regex; a tag is a space"),
}
REVIEWED = dict.fromkeys(STEPS, True)
BLIND = dict.fromkeys(STEPS, False)

# T237's printed control counts: (burst pages, pages).
PRINTED = {"A": {"hybrid": (2, 109), "timm": (2, 106), "jump": (8, 109)},
           "B": {"hybrid": (2, 81), "timm": (1, 49), "jump": (8, 81)}}


def voynich_pages(path, lang, how):
    pages, current = [], None
    for line in path.read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\w+)>\s+(<!.*>)?", line)
        if head:
            variables = dict(re.findall(r"\$(\w)=(\w+)", head.group(2) or ""))
            current = {"name": head.group(1), "vars": variables, "tokens": []}
            pages.append(current)
            continue
        locus = re.match(r"<f\w+\.\w+,.(\w)\w?>\s*(.*)", line)
        if not locus or locus.group(1) != "P":
            continue
        text = re.sub(r"<->" if how["gap_joins"] else r"<[-~]>", " ", locus.group(2))
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = text.replace("{", "").replace("}", "")
        text = re.sub(r"@(\d+);", lambda m: chr(0xE000 + int(m.group(1))), text)
        tokens = [t for t in re.split(r"[.,\s]+", text) if t]
        if how["letters_only"]:
            tokens = [t for t in tokens if re.fullmatch(r"[a-z]+", t)]
        current["tokens"] += tokens
    return [p for p in pages if p["vars"].get("L") == lang and p["tokens"]]


def letters(text, how):
    text = text.lower()
    if how["uv_ij"]:
        text = text.replace("j", "i").replace("v", "u")
    return re.findall(r"[a-z]+" if how["ascii_words"] else r"[^\W\d_]+", text)


def pliny_words(path, how):
    books = {str(n) for n in range(20, 28)}
    if how["regex_tags"]:
        source = path.read_text(encoding="utf-8")
        parts = re.split(r'<div type="textpart" subtype="book" n="(\d+)">', source)
        kept = []
        for number, body in zip(parts[1::2], parts[2::2]):
            if number in books:
                body = re.sub(r"<note\b.*?</note>|<bibl\b.*?</bibl>|<head\b.*?</head>", " ",
                              body, flags=re.S)
                kept.append(html.unescape(re.sub(r"<[^>]+>", " ", body)))
        return letters(" ".join(kept), how)
    ns = "{http://www.tei-c.org/ns/1.0}"
    skip = {ns + "note", ns + "bibl", ns + "head"}
    parts = []

    def walk(element):
        if element.tag not in skip:
            parts.append(element.text or "")
            for child in element:
                walk(child)
                parts.append(child.tail or "")

    for book in ET.parse(path).getroot().iter(ns + "div"):
        if book.get("subtype") == "book" and book.get("n") in books:
            walk(book)
            parts.append(" ")
    return letters("".join(parts), how)


def cut(words, sizes):
    pages, start = [], 0
    for size in sizes:
        pages.append(words[start:start + size])
        start += size
    if start > len(words):
        raise SystemExit("text too short")
    return pages


def score(pages, names, how):
    seen, novelty, kept, sizes = set(), [], [], []
    for name, tokens in zip(names, pages):
        if len(tokens) < 50 and not how["short_in_history"]:
            continue
        new = set(tokens) - seen
        seen |= new
        if len(tokens) >= 50:
            novelty.append(len(new) / len(tokens))
            kept.append(name)
            sizes.append(len(tokens))
    residual = [v - median(novelty[max(0, i - 4):i] + novelty[i + 1:i + 5])
                for i, v in enumerate(novelty)]
    centre = 0 if how["uncentred_mad"] else median(residual)
    scale = 1.4826 * median(abs(r - centre) for r in residual)
    z = [r / scale for r in residual]
    bursts = [i for i, v in enumerate(z) if v >= 3]
    return {
        "pages": len(kept),
        "bursts": len(bursts),
        "per100": 100 * len(bursts) / len(kept),
        "max_z": max(z),
        "burst_pages": [kept[i] for i in bursts],
        "series": [[kept[i], sizes[i], round(novelty[i], 6), round(residual[i], 6),
                    round(z[i], 4)] for i in range(len(kept))],
    }


def count(data, how):
    words = pliny_words(data / "pliny" / "phi0978.phi001.perseus-lat2.xml", how)
    result = {"pliny_words": len(words)}
    for lang in "AB":
        pages = voynich_pages(data / "ivtff" / "ZL3b-n.txt", lang, how)
        voynich = score([p["tokens"] for p in pages], [p["name"] for p in pages], how)
        voynich["burst_vars"] = {p["name"]: p["vars"] for p in pages
                                 if p["name"] in voynich["burst_pages"]}
        cuts = cut(words, [len(p["tokens"]) for p in pages])
        pliny = score(cuts, [f"p{i + 1}" for i in range(len(cuts))], how)
        result[lang] = {"voynich": voynich, "pliny": pliny}
    return result


def brief(result):
    out = []
    for lang in "AB":
        for text, r in result[lang].items():
            names = " " + " ".join(r["burst_pages"]) if text == "voynich" else ""
            out.append(f"{lang} {text} {r['pages']}/{r['bursts']}/{r['per100']:.1f}/"
                       f"{r['max_z']:.1f}{names}")
    return "; ".join(out)


def calls(result):
    out = {}
    for lang in "AB":
        rate = {k: 100 * n / d for k, (n, d) in PRINTED[lang].items()}
        smooth = [result[lang]["pliny"]["per100"], rate["hybrid"], rate["timm"]]
        v, jump = result[lang]["voynich"]["per100"], rate["jump"]
        out[lang] = ("control-failed" if not jump > max(smooth)
                     else "bursts" if v > max(smooth) and v >= jump / 2
                     else "smooth" if v <= median(smooth) else "undecided")
    found = set(out.values())
    out["verdict"] = ("control-failed" if "control-failed" in found
                      else "supported" if "bursts" in found
                      else "refuted" if found == {"smooth"} else "undecided")
    return out


def write_csv(path, rows):
    with path.open("w", newline="") as handle:
        csv.writer(handle, lineterminator="\n").writerows(rows)


def checks(result, out):
    target = {("A", "voynich"): ("109", "5", "4.6", "4.2"),
              ("B", "voynich"): ("81", "2", "2.5", "3.2"),
              ("A", "pliny"): ("109", "0", "0.0", "2.9"),
              ("B", "pliny"): ("81", "3", "3.7", "3.5")}
    rows = []

    def add(name, want, got, deciding):
        rows.append([name, want, got, "exact", deciding, "yes" if want == got else "no"])

    for (lang, text), want in target.items():
        r = result[lang][text]
        got = (str(r["pages"]), str(r["bursts"]), f"{r['per100']:.1f}", f"{r['max_z']:.1f}")
        for label, w, g in zip(("pages", "burst pages", "per 100", "max z"), want, got):
            add(f"{lang} {text} {label}", w, g, "yes")
    five = result["A"]["voynich"]
    add("A voynich burst page names", "f1r f17r f58r f87v f96v", " ".join(five["burst_pages"]),
        "yes")
    call = calls(result)
    for lang in "AB":
        jump = 100 * PRINTED[lang]["jump"][0] / PRINTED[lang]["jump"][1]
        smooth = [result[lang]["pliny"]["per100"]] + [100 * n / d for k, (n, d) in
                                                      PRINTED[lang].items() if k != "jump"]
        add(f"{lang} positive passes", "yes", "yes" if jump > max(smooth) else "no", "yes")
    add("A call", "bursts", call["A"], "yes")
    add("B call", "smooth", call["B"], "yes")
    add("verdict of T237", "supported", call["verdict"], "yes")
    for lang, rates in (("A", {"hybrid": "1.8", "timm": "1.9", "jump": "7.3"}),
                        ("B", {"hybrid": "2.5", "timm": "2.0", "jump": "9.9"})):
        for k, want in rates.items():
            n, d = PRINTED[lang][k]
            add(f"{lang} {k} printed rate from its printed counts", want, f"{100 * n / d:.1f}",
                "no")
    b_median = median([result["B"]["pliny"]["per100"], 200 / 81, 100 / 49])
    add("F365 B smooth-control median", "2.5", f"{b_median:.1f}", "no")
    a_top = max(result["A"]["pliny"]["per100"], 200 / 109, 200 / 106)
    add("F365 A smooth-control top", "1.9", f"{a_top:.1f}", "no")
    for page, key, want in (("f1r", "I", "T"), ("f58r", "I", "S"), ("f58r", "H", "3"),
                            ("f17r", "I", "H"), ("f87v", "I", "H"), ("f96v", "I", "H")):
        got = five["burst_vars"].get(page, {}).get(key, "not a burst page")
        add(f"F365 {page} ${key}", want, got, "no")
    write_csv(out / "checks.csv",
              [["name", "T237", "recount", "tolerance", "deciding", "pass"]] + rows)
    failed = [r for r in rows if r[5] == "no"]
    print("checks", len(rows), "deciding", sum(r[4] == "yes" for r in rows), "failed", len(failed))
    for r in failed:
        print("FAIL", r)


def main():
    data, out = Path(sys.argv[1]), Path(sys.argv[2])
    result = count(data, REVIEWED)
    (out / "counts.json").write_text(json.dumps(result, indent=1) + "\n")
    print("pliny words", result["pliny_words"])
    print("reviewed convention:", brief(result), calls(result))
    blind = count(data, BLIND)
    print("blind reading:", brief(blind), calls(blind))
    checks(result, out)
    rows = [["step", "plan reading", "reviewed code",
             "pages/bursts/per100/maxz with only this step at the plan reading", "A call", "B call",
             "verdict"]]
    for step, (name, mine, theirs) in STEPS.items():
        other = count(data, {**REVIEWED, step: False})
        call = calls(other)
        rows.append([name, mine, theirs, brief(other), call["A"], call["B"], call["verdict"]])
    for name, value in (("Loci counted", "paragraph loci"), ("Pliny selection", "books 20-27"),
                        ("Pliny start for each layout", "first word")):
        rows.append([name, value, value, "same reading", "", "", ""])
    write_csv(out / "unstated.csv", rows)


if __name__ == "__main__":
    main()
