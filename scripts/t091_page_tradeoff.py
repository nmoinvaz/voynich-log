"""T091: per B page, partial Spearman of line-final -m share vs line-final -in share controlling words per line.
Usage: t091_page_tradeoff.py REPO BIBLES WORK DL"""
import math, random, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t063_two_processes import rank, spearman  # noqa: E402

def partial(x, y, z):
    rxy, rxz, ryz = spearman(x, y), spearman(x, z), spearman(y, z)
    return (rxy - rxz * ryz) / math.sqrt((1 - rxz ** 2) * (1 - ryz ** 2))

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); pg = defaultdict(list)
    for r in vx.lines():
        if r["lang"] == "B" and len(r["words"]) >= 3: pg[r["page"]].append(r["words"])
    P = [v for v in pg.values() if len(v) >= 10]
    m = [sum(l[-1].endswith("m") for l in p) / len(p) for p in P]
    n = [sum(l[-1].endswith("in") for l in p) / len(p) for p in P]
    z = [sum(map(len, p)) / len(p) for p in P]
    pr = partial(m, n, z); rnd = random.Random(0); nn = n[:]; hits = 0
    for _ in range(2000):
        rnd.shuffle(nn); hits += partial(m, nn, z) <= pr
    print(f"B pages with >= 10 lines: {len(P)}")
    print(f"| Measure | Value |\n|---|---:|\n| Spearman (-m share, -in share) | {spearman(m, n):+.2f} |\n| Spearman (-m share, words per line) | {spearman(m, z):+.2f} |\n| Spearman (-in share, words per line) | {spearman(n, z):+.2f} |\n| Partial rho (-m vs -in given line length) | {pr:+.2f} |\n| One-sided permutation p | {(hits + 1) / 2001:.3f} |")
