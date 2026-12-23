"""Descriptive reconstruction of spread.log from pooled pages without group scores."""
import csv
import sys
from collections import Counter, defaultdict
from math import sqrt
from pathlib import Path
from statistics import mean, stdev

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t520_line_hands as h
import vx


def positions(lines):
    for words, start, _ in lines:
        for j, word in enumerate(words):
            g = ["^", *word, "$"]
            for k, glyph in enumerate(word):
                pos = (int(start), h.bounds(len(words), j), h.bounds(len(word), k))
                yield glyph, g[k], g[k + 2], pos


def residuals(pages, key):
    pooled = defaultdict(Counter)
    counts = []
    for page in pages:
        by_cell = defaultdict(Counter)
        for row in page:
            cell = key(*row[1:])
            pooled[cell][row[0]] += 1
            by_cell[cell][row[0]] += 1
        counts.append(by_cell)
    for letter in "oae":
        values = []
        for page, cells in zip(pages, counts):
            error = 0
            for cell, own in cells.items():
                ref = pooled[cell]
                error += own[letter] - sum(own.values()) * ref[letter] / sum(ref.values())
            values.append(error / len(page))
        yield letter, stdev(values)


def definitions(pages, counts, n, slots):
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["measure", "definition", "sd_o", "sd_a", "sd_e", "sd_ratio"])
    for pooled in (False, True):
        floors = []
        for letter, sizes in (("o", n), ("a", slots)):
            p = (sum(c[letter] for c in counts) / sum(sizes) if pooled else
                 mean(c[letter] / size for c, size in zip(counts, sizes)))
            floors.append(sqrt(p * (1 - p) / mean(sizes)))
        out.writerow(["binomial", "pooled" if pooled else "page mean", floors[0], "", "", floors[1]])
    for mask in range(1, 8):
        indices = [j for j in range(3) if (1 << j) & mask]
        desc = "+".join(["start", "word", "glyph"][j] for j in indices)
        for with_neighbors in (False, True):
            def key(l, r, pos):
                return ((l, r) if with_neighbors else ()) + tuple(pos[j] for j in indices)
            values = [f"{s:.4f}" for _, s in residuals(pages, key)]
            out.writerow(["neighbors+pos" if with_neighbors else "pos", desc, *values, ""])


def main():
    repo, dl = Path(sys.argv[1]), Path(sys.argv[4])
    vx.setup(repo, dl)
    info = h.t.page_info(repo / "voynich_20261028/data/ZL3b-n.txt")
    lines = list(h.load_pages(repo, info).values())
    pages = [list(positions(rows)) for rows in lines]
    lengths = list(map(len, lines))
    counts = [Counter(row[0] for row in page) for page in pages]
    n = list(map(len, pages))
    slots = [c["o"] + c["a"] for c in counts]
    if sys.argv[-1] == "--definitions":
        definitions(pages, counts, n, slots)
        return
    rows = [[len(pages), sum(lengths)], [mean(lengths), min(lengths), max(lengths)]]
    floors = []
    for letter, sizes in (("o", n), ("a", n), ("a", slots)):
        rates = [c[letter] / size for c, size in zip(counts, sizes)]
        rows.append([mean(rates), stdev(rates)])
        p = mean(rates)
        floors.append([sqrt(p * (1 - p) / mean(sizes))])
    rows.extend([floors[0], floors[2]])
    contexts = [lambda l, r, pos: (), lambda l, r, pos: pos, lambda l, r, pos: l,
                lambda l, r, pos: (l, r), lambda l, r, pos: (l, r, pos)]
    spreads = [dict(residuals(pages, key)) for key in contexts]
    rows.extend([[d[c]] for c in "oae" for d in spreads])
    old = Path(__file__).resolve().parents[1] / "results/t520/spread.log"
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["line", "archive", "reconstruction", "agreement"])
    for i, (s, values) in enumerate(zip(old.read_text().splitlines(), rows, strict=True), 1):
        original = [float(t) for t in s.split() if t[0].isdigit()]
        if i > 7:
            values = [round(v, 4) for v in values]
        match = all(abs(x - y) < 1e-14 for x, y in zip(original, values, strict=True))
        out.writerow([i, s, " ".join(map(str, values)), "yes" if match else "no"])


if __name__ == "__main__":
    main()
