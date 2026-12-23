"""T1499: recount of T111 from the report. Usage: t1499_recount.py DL_DIR OUT_JSON"""
import html
import json
import math
import random
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

SENTENCE = set(".;:?!\u00b7\u0387")
DRAWS = 200
SHUFFLES = 20


def fold(text):
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return text.lower().replace("\u03c2", "\u03c3")


def tokens(text):
    """Words, and the sentence marks and commas between them."""
    out, word = [], []
    for c in fold(text):
        if c.isalpha():
            word.append(c)
            continue
        if word:
            out.append("".join(word))
            word = []
        if c in SENTENCE:
            out.append(".")
        elif c == ",":
            out.append(",")
    if word:
        out.append("".join(word))
    return out


def classify(streams):
    pairs = {"none": [], "sentence": [], "comma": []}
    words = 0
    for stream in streams:
        prev, marks = None, set()
        for t in stream:
            if t in (".", ","):
                marks.add(t)
                continue
            words += 1
            if prev is not None:
                kind = "sentence" if "." in marks else "comma" if marks else "none"
                pairs[kind].append((prev[-1], t[0]))
            prev, marks = t, set()
    return words, pairs


def apicius(dl):
    parts = []
    for i in range(1, 6):
        raw = (dl / "apicius" / f"apicius{i}.shtml").read_bytes()
        try:
            s = raw.decode("utf-8")
        except UnicodeDecodeError:
            s = raw.decode("cp1252")
        s = re.search(r"(?is)<body[^>]*>(.*?)</body>", s).group(1)
        s = re.sub(r"(?is)<p\s+class=pagehead>.*?</p>", " ", s)
        s = re.sub(r"(?is)<table.*?</table>", " ", s)
        s = re.sub(r"<[^>]*>", " ", s)
        parts.append(html.unescape(s).replace("\u00ad", ""))
    return [tokens(" ".join(parts))]


def tei(path):
    s = path.read_text(encoding="utf-8")
    s = s[s.index("<body"):s.index("</body>")]
    s = re.sub(r"<!--.*?-->", " ", s, flags=re.S)
    for name in ("note", "head", "sic"):
        s = re.sub(rf"<{name}\b[^>]*(?<!/)>.*?</{name}>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]*>", "", s)
    return [tokens(html.unescape(s))]


def dante(dl):
    body = (dl / "verse" / "dante.txt").read_text(encoding="utf-8-sig")
    body = body[body.index("*** START"):body.index("*** END")]
    body = body[:body.index("TAVOLA DEI CARATTERI SPECIALI")]
    lines, started = [], False
    for line in body.splitlines():
        if "\u2022 Canto" in line:
            started = True
            continue
        if not started or not re.match(r"  \S", line):
            continue
        s = line.strip()
        if s == s.upper():
            continue
        lines.append(tokens(s))
    return lines


def voynich_words(text):
    text = re.sub(r"<->", ".", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    words = []
    for w in re.split(r"[.,\s]+", text.strip()):
        if not w:
            continue
        if re.fullmatch(r"[a-z]+", w):
            words.append(re.findall(r"c[tkpf]h|ch|sh|[a-z]", w))
        else:
            words.append(None)
    return words


def voynich(dl):
    out = {lang: {"none": [], "line": []} for lang in "AB"}
    lang, prev = None, None
    for raw in (dl / "ivtff" / "ZL3b-n.txt").read_text(encoding="latin-1").splitlines():
        if raw.startswith("#"):
            continue
        header = re.match(r"<(f\w+)>\s", raw)
        if header:
            m = re.search(r"\$L=(\w)", raw)
            lang, prev = m.group(1) if m else None, None
            continue
        locus = re.match(r"<f\w+\.\w+,(.)(\w)\w*(?:;\w)?>\s+(.*)", raw)
        if not locus or locus.group(2) != "P" or lang not in out:
            continue
        text = locus.group(3)
        words = voynich_words(text)
        if not words:
            continue
        if "<%>" in text:
            prev = None
        first, last = words[0], words[-1]
        if prev and first:
            out[lang]["line"].append((prev[-1], first[0]))
        for a, b in zip(words, words[1:]):
            if a and b:
                out[lang]["none"].append((a[-1], b[0]))
        prev = None if "<$>" in text else last
    return out


def plogp(counts):
    return sum(c * math.log2(c) for c in counts.values())


def coupling(pairs, rng):
    n = len(pairs)
    left = [a for a, _ in pairs]
    right = [b for _, b in pairs]
    base = math.log2(n) - (plogp(Counter(left)) + plogp(Counter(right))) / n
    real = base + plogp(Counter(pairs)) / n
    shuffled = []
    for _ in range(SHUFFLES):
        rng.shuffle(right)
        shuffled.append(base + plogp(Counter(zip(left, right))) / n)
    return real - sum(shuffled) / SHUFFLES, sd(shuffled), real


def sd(xs):
    m = sum(xs) / len(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def kept(cls, none, key):
    n_c, sd_perm, raw = coupling(cls, random.Random(f"t1499 {key} class"))
    rng = random.Random(f"t1499 {key} draws")
    samples = [coupling(rng.sample(none, len(cls)), rng)[0] for _ in range(DRAWS)]
    mean = sum(samples) / DRAWS
    return {
        "pairs": len(cls), "kept": n_c / mean, "class_coupling": n_c, "class_mi": raw,
        "sample_mean": mean, "sample_sd": sd(samples), "perm_sd": sd_perm,
    }


def main():
    dl, out = Path(sys.argv[1]), Path(sys.argv[2])
    texts = {
        "apicius": lambda: apicius(dl),
        "herodotus": lambda: tei(dl / "herodotus" / "herodotus.xml"),
        "dioscorides": lambda: tei(dl / "dioscorides" / "dioscorides.xml"),
        "dante": lambda: dante(dl),
    }
    result = {}
    for name, load in texts.items():
        words, pairs = classify(load())
        row = {"words": words, "pairs": {k: len(v) for k, v in pairs.items()}}
        for kind in ("sentence", "comma"):
            row[kind] = kept(pairs[kind], pairs["none"], f"{name} {kind}")
            print(name, kind, words, row[kind]["pairs"], f"{row[kind]['kept']:.4f}",
                  file=sys.stderr, flush=True)
        result[name] = row
    for lang, pairs in voynich(dl).items():
        row = {"pairs": {k: len(v) for k, v in pairs.items()}}
        row["line"] = kept(pairs["line"], pairs["none"], f"voynich {lang}")
        print("voynich", lang, row["pairs"], f"{row['line']['kept']:.4f}",
              file=sys.stderr, flush=True)
        result[f"voynich_{lang}"] = row
    out.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
