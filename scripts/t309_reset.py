"""T309: cylinder restarted at each line: does word choice at positions 2-6 depend on the position?
Usage: t309_reset.py REPO BIBLES WORK DL"""
import random, statistics, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from t223_solver3 import pliny  # noqa: E402
from t307_cylinder import voynich, cylinder, VOCAB  # noqa: E402

MINLEN, POS, TOPW, SHUF, T, SEEDS, NEG = 8, range(1, 6), 30, 200, 4.0, range(1, 6), 20

def cramer(rows, top):
    tab = [Counter(w if w in top else None for w in col) for col in rows]; N = sum(map(len, rows)); cats = set().union(*tab)
    tot = Counter()
    for t in tab: tot.update(t)
    chi = sum((t[c] - len(col) * tot[c] / N) ** 2 / (len(col) * tot[c] / N) for t, col in zip(tab, rows) for c in cats)
    return (chi / (N * (min(len(rows), len(cats)) - 1))) ** .5

def score(pages, seed=7):
    lines = [ln for pg in pages for ln in pg if len(ln) >= MINLEN]
    top = {w for w, _ in Counter(w for ln in lines for w in ln[1:-1]).most_common(TOPW)}
    cols = lambda ls: [[ln[p] for ln in ls] for p in POS]
    v = cramer(cols(lines), top); rnd = random.Random(seed); null = []
    for _ in range(SHUF):
        sh = []
        for ln in lines:
            mid = [ln[p] for p in POS]; rnd.shuffle(mid); sh.append([None] + mid)
        null.append(cramer(cols(sh), top))
    return v, (v - statistics.mean(null)) / (statistics.stdev(null) or 1e-12)

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]); letters = "".join(pliny(Path(sys.argv[4]), range(20, 28)))
    print("## T309: cylinder restarted at each line: position x word at positions 2-6 (lines >= 8 words)\n")
    print("| Text | Layout | Disks | Runs | Cramer's V (mean) | z vs in-line shuffle (mean) | z > 4 |\n|---|---|---:|---:|---:|---:|---:|")
    pos_hits, neg_hits, pos_v, V = [], [], {}, {}
    for L in "AB":
        pages = voynich(repo, L); layout = [[len(ln) for ln in pg] for pg in pages]
        vocab = [w for w, _ in Counter(w for pg in pages for ln in pg for w in ln).most_common(VOCAB)]
        for mode, n, seeds in (("reset each line", 7, SEEDS), ("reset each line", 12, SEEDS), ("random disk", 7, range(100, 100 + NEG))):
            rs = [score(cylinder(letters, layout, vocab, n, 1, s, mode)) for s in seeds]; hits = [z > T for _, z in rs]
            (pos_hits if mode != "random disk" else neg_hits).extend(hits)
            if mode != "random disk": pos_v[(L, n)] = statistics.mean(v for v, _ in rs)
            print(f"| Cylinder, {mode} | {L} | {n} | {len(rs)} | {statistics.mean(v for v, _ in rs):.3f} | {statistics.mean(z for _, z in rs):+.1f} | {sum(hits)}/{len(hits)} |", flush=True)
        V[L] = score(pages); print(f"| Voynich | {L} | ? | 1 | {V[L][0]:.3f} | {V[L][1]:+.1f} | - |", flush=True)
    ok = sum(pos_hits) / len(pos_hits) >= .9 and 1 - sum(neg_hits) / len(neg_hits) >= .9; half = min(pos_v.values()) / 2
    print(f"\n- Controls (positive {sum(pos_hits)}/{len(pos_hits)} >= 90%; negative false alarms {sum(neg_hits)}/{len(neg_hits)}): {'PASS' if ok else 'FAIL'}")
    for L in "AB":
        v, z = V[L]; verdict = "cylinder-like" if z > T and v >= half else "refuted" if v < half else "undecided"
        print(f"- Voynich {L}: V {v:.3f} (half the smallest positive V {half:.3f}), z {z:+.1f} -> {verdict if ok else 'no verdict'}")
