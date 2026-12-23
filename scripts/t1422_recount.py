import csv
import re
import sys
from pathlib import Path

UNITS = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
HEADER = re.compile(r"^<([^.,>]+)>\s*(<!.*)?$")
LOCUS = re.compile(r"^<([^.>]+)\.[^,>]+,([^>]+)>\s*(.*)$")


def tokens(path):
    lang = {}
    out = {"A": [], "B": []}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            continue
        head = HEADER.match(line)
        if head:
            found = re.search(r"\$L=(\w)", line)
            lang[head[1]] = found[1] if found else None
            continue
        locus = LOCUS.match(line)
        if not locus or lang.get(locus[1]) not in out:
            continue
        text = re.sub(r"<[-~]>", ".", locus[3])
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
        text = text.replace("{", "").replace("}", "")
        out[lang[locus[1]]] += [w for w in re.split(r"[.,\s]+", text) if re.fullmatch("[a-z]+", w)]
    return out


def stats(lengths):
    n = len(lengths)
    mean = sum(lengths) / n
    m2 = sum((x - mean) ** 2 for x in lengths) / n
    m3 = sum((x - mean) ** 3 for x in lengths) / n
    return n, mean, m2 ** 0.5 / mean, m3 / m2 ** 1.5


def main():
    words = tokens(sys.argv[1])
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["language", "unit", "tokens", "mean", "cv", "skewness"])
    for lang, group in words.items():
        for unit, size in (("glyphs", lambda w: len(UNITS.findall(w))), ("letters", len)):
            n, mean, cv, skew = stats([size(w) for w in group])
            out.writerow([lang, unit, n, f"{mean:.6f}", f"{cv:.6f}", f"{skew:.6f}"])


main()
