import collections
import csv
import math
import os
import re
import sys

DATA = os.path.expanduser("~/Source/voynich-log/dl/ivtff/ZL3b-n.txt")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def loci(path):
    lang = None
    with open(path, encoding="latin-1") as f:
        for row in f:
            head = re.match(r"<f[^.>]+>\s+(.*)", row)
            if head:
                m = re.search(r"\$L=(\w)", head[1])
                lang = m[1] if m else None
                continue
            m = re.match(r"<f[^>]*\.\d+,.(\w)\w>\s+(.*)", row)
            if m and lang in ("A", "B") and m[1] == "P":
                yield lang, m[2].rstrip()


def words(text):
    text = re.sub(r"<![^>]*>|<%>|<\$>", "", text)
    text = re.sub(r"<[^>]*>", ".", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"[{}']", "", text).lower()
    return [w if re.fullmatch("[a-z]+", w) else None for w in re.split(r"[.,]", text) if w]


def table(pairs):
    cells = collections.Counter(pairs)
    n = sum(cells.values())
    ends, starts = collections.Counter(), collections.Counter()
    for (e, s), c in cells.items():
        ends[e] += c
        starts[s] += c
    rows = []
    for e in ends:
        for s in starts:
            obs = cells[e, s]
            exp = ends[e] * starts[s] / n
            score = obs * math.log2(obs / exp) if obs else 0.0
            rows.append((e, s, obs, exp, score))
    mi = math.fsum(r[4] for r in rows) / n
    return n, mi, rows


def main(out):
    pairs = {"A": [], "B": []}
    for lang, text in loci(DATA):
        w = words(text)
        for a, b in zip(w, w[1:]):
            if a and b:
                pairs[lang].append((GLYPH.findall(a)[-1], GLYPH.findall(b)[0]))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "totals.csv"), "w", newline="") as f:
        t = csv.writer(f, lineterminator="\n")
        t.writerow(["lang", "pairs", "mi_bits"])
        with open(os.path.join(out, "cells.csv"), "w", newline="") as g:
            c = csv.writer(g, lineterminator="\n")
            c.writerow(["lang", "list", "rank", "end", "start", "observed", "expected", "ratio", "share_pct"])
            for lang in "AB":
                n, mi, rows = table(pairs[lang])
                t.writerow([lang, n, f"{mi:.6f}"])
                top = sorted(rows, key=lambda r: (-r[4], r[0], r[1]))[:10]
                low = sorted(rows, key=lambda r: (r[4], r[0], r[1]))[:5]
                for name, picked in (("top", top), ("avoided", low)):
                    for rank, (e, s, obs, exp, score) in enumerate(picked, 1):
                        c.writerow([lang, name, rank, e, s, obs, f"{exp:.4f}",
                                    f"{obs / exp:.4f}", f"{100 * score / (n * mi):.4f}"])


if __name__ == "__main__":
    main(sys.argv[1])
