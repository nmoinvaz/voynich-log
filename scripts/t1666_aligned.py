"""The recount's manuscript fits under the reviewed code's conventions, set beside its score.json.

usage: t1666_aligned.py <dl> <table.json> <reviewed score.json> <outdir>
"""
import csv, json, random, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1666_recount as R


def fit(groups):
    """every page is resampled, also one with no rows, by randrange"""
    parts = [R.stats(rows) for rows in groups]
    n = len(parts)
    point = R.solve(parts, [(p, 1) for p in range(n)])
    rng = random.Random(1647)
    draws = [[], [], []]
    for _ in range(R.B):
        weights = [0] * n
        for _ in range(n):
            weights[rng.randrange(n)] += 1
        for i, v in enumerate(R.solve(parts, [(p, w) for p, w in enumerate(weights) if w])):
            draws[i].append(v)
    out = {}
    for i, name in enumerate(R.VARS):
        s = sorted(draws[i])
        out[name] = {"b": point[i], "lo": s[24], "hi": s[-25]}
    return out


def pair_fit(groups, k):
    """one glyph pair's slopes under the pooled resamples"""
    return fit([[x for x in r if x[1] == k] for r in groups])


def main(dl, table_path, theirs_path, out):
    table = json.load(open(table_path))["GC"]
    table["!"] = "!"  # a word with a native ! is dropped
    theirs = json.load(open(theirs_path))
    rows = []
    for label, file, tab in (("GC2a", "GC2a-n.txt", table), ("IT2a", "IT2a-n.txt", None)):
        pages = R.load(f"{dl}/ivtff/{file}", tab)
        tw = sorted(R.twins(pages), key=lambda t: (R.PAIRS.index(t[0]), t[1], t[2]))
        groups = R.rows_of(pages, tw)
        print(label, "twin rows", sum((t[0] == a) + (t[0] == b) for p in pages for t in R.walk(p)
                                      for _, a, b in tw))
        for lines, keep in (("all lines", lambda x: True), ("without first lines", lambda x: not x[6])):
            for part, lang in (("all", None), ("Currier A", "A"), ("Currier B", "B")):
                g = [[x for x in r if keep(x)] for l, r in groups if lang in (None, l)]
                for key, k in (("pooled", None), ("ch", 0), ("o", 1), ("t", 2)):
                    mine = fit(g) if k is None else pair_fit(g, k)
                    other = theirs[label][lines][part][key]
                    for v in ("c", "g"):
                        for mk, tk in (("b", f"b_{v}"), ("lo", f"{v}_low"), ("hi", f"{v}_high")):
                            diff = abs(mine[v][mk] - other[tk])
                            rows.append([label, lines, part, key, tk, f"{other[tk]:+.6f}",
                                         f"{mine[v][mk]:+.6f}", "match" if diff < 1e-9 else "differs"])
    with open(f"{out}/aligned.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["file", "lines", "pages", "fit", "value", "reviewed", "recount", "result"])
        w.writerows(rows)
    print(Counter(r[-1] for r in rows))


if __name__ == "__main__":
    main(*sys.argv[1:])
