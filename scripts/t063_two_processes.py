"""T063: per-page neighbor-relative excess vs edge-coupling excess, Spearman correlation.
Usage: t063_two_processes.py REPO BIBLES WORK DL"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t045_separators import mi  # noqa: E402
from t054_selfcite import share  # noqa: E402

def rank(x):
    o = sorted(range(len(x)), key=lambda i: x[i]); r = [0] * len(x)
    for k, i in enumerate(o): r[i] = k
    return r

def spearman(a, b):
    ra, rb = rank(a), rank(b); n = len(a); ma = mb = (n - 1) / 2
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb)); den = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return num / den

def perm_p(a, b, rho, n=2000):
    rnd = random.Random(0); bb = b[:]; hits = 0
    for _ in range(n):
        rnd.shuffle(bb); hits += abs(spearman(a, bb)) >= abs(rho)
    return (hits + 1) / (n + 1)

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    print("| Group | Pages | Spearman rho | p |\n|---|---:|---:|---:|")
    for L in "AB":
        pgs = [p for p in vx.voynich_pages(L) if len(p) >= 150]; rel, edge = [], []
        for p in pgs:
            sh = [vx.shuffle_within([p], s)[0] for s in range(5)]
            rel.append(share([p]) - sum(share([q]) for q in sh) / 5)
            pr = lambda q: [(vx.glyphs(q[i])[-1], vx.glyphs(q[i + 1])[0]) for i in range(len(q) - 1)]
            edge.append(mi(pr(p)) - sum(mi(pr(q)) for q in sh) / 5)
        rho = spearman(rel, edge); print(f"| Voynich {L} | {len(pgs)} | {rho:+.2f} | {perm_p(rel, edge, rho):.3f} |")
