"""T388 check 2 (exploratory): is the in-line junction a position-in-line effect (Feaster 2022)?
Junction = MI(last glyph of word i, first glyph of word i+1), in-line pairs, ZL paragraph text.
Null 1 (T327): right word permuted within its own line and place class (first/second/mid/last).
Null 2: right word permuted among right words of the same page, line class and tenth of the line
(relative position k/(n-1)), so each glyph keeps its place in the line but loses its left neighbour.
Usage: c2_junction_position.py REPO BIBLES WORK DL"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, "/Users/nathan/Source/voynich-log-t388/scripts")
import t325_oddity_screen as T  # noqa: E402

NPERM = 200


def mi(a, b):
    import math
    n = len(a); ca, cb, cab = collections.Counter(a), collections.Counter(b), collections.Counter(zip(a, b))
    return sum(c / n * math.log2(c * n / (ca[x] * cb[y])) for (x, y), c in cab.items())


def pairs(paras):
    out = []
    for pi, p in enumerate(paras):
        nl = len(p["lines"])
        for li, l in enumerate(p["lines"]):
            n = len(l)
            for k in range(1, n):
                out.append((l[k - 1][-1], l[k][0], (pi, li, T.posclass(k, n)), (p["page"], T.lineclass(li, nl), k == n - 1, min(9, int(10 * k / max(n - 1, 1))))))
    return out


def run(P, key, r):
    A = [p[0] for p in P]; B = [p[1] for p in P]; g = collections.defaultdict(list)
    for i, p in enumerate(P): g[p[key]].append(i)
    o = mi(A, B); nul = []
    for _ in range(NPERM):
        nb = B[:]
        for idx in g.values():
            v = [B[i] for i in idx]; r.shuffle(v)
            for i, x in zip(idx, v): nb[i] = x
        nul.append(mi(A, nb))
    m, s = statistics.mean(nul), statistics.pstdev(nul) or 1e-9
    return o, o - m, (o - m) / s


if __name__ == "__main__":
    T.mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); rows = T.zl_lines(repo); hdr = T.headers(repo)
    print("| Text | Pairs | MI (bits) | Null 1 (T327, own line) excess / z | Null 2 (same page, tenth of line) excess / z |\n|---|---:|---:|---:|---:|")
    for lang in "AB":
        paras = T.build(rows, lang, hdr)
        texts = [(f"Voynich {lang}", paras), (f"Pliny poured ({lang})", T.latin(paras, T.pliny(Path(sys.argv[4]), range(20, 28)), 0 if lang == "A" else 60000))]
        for name, pa in texts:
            P = pairs(pa); r = random.Random(388)
            o, e1, z1 = run(P, 2, r); _, e2, z2 = run(P, 3, r)
            print(f"| {name} | {len(P):,} | {o:.3f} | {e1:+.3f} / {z1:.1f} | {e2:+.3f} / {z2:.1f} |", flush=True)
