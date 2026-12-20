"""T135 odd-even word contrast with edges dropped and controls; T136 -m by physical fill; T137 vertical
glyph avoidance by word position. Usage: t135_137.py REPO BIBLES WORK DL"""
import random, statistics, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import vx  # noqa: E402
from t106_verse import dante  # noqa: E402
from t117_122 import verses  # noqa: E402
from t130_133 import js, zl_lines  # noqa: E402

def contrast(lns, reps=200, seed=4):
    mids = [l[2:-2] for l in lns if len(l) >= 7]
    groups = [[Counter(w) for w in m] for m in mids]
    def score(assign):
        a, b = Counter(), Counter()
        for g, s in zip(groups, assign):
            for x, side in zip(g, s): (a if side else b).update(x)
        return js(a, b)
    par = score([[i % 2 == 0 for i in range(len(g))] for g in groups])
    blk = score([[(i // 2) % 2 == 0 for i in range(len(g))] for g in groups])
    rnd = random.Random(seed); sh = sorted(score([[rnd.random() < 0.5 for _ in g] for g in groups]) for _ in range(reps))
    m = sum(sh) / reps
    return len(mids), par / m, blk / m, sum(s < par for s in sh) / reps

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); dl = Path(sys.argv[4]); Z = zl_lines(Path(sys.argv[1]))
    print("## T135: odd vs even word positions, 2 words dropped at each line end\n\n| Text | Lines | Parity ratio | Block-split ratio | Parity percentile |\n|---|---:|---:|---:|---:|")
    sets = {f"Voynich {L}": [[tuple(x) for x in w] for lg, _, w, _, _ in Z if lg == L] for L in "AB"}
    sets["Dante verse"] = dante(dl); sets["Latin Bible verses"] = verses("Latin")
    for n, l in sets.items():
        k, p, b, pc = contrast(l); print(f"| {n} | {k:,} | {p:.2f} | {b:.2f} | {pc:.0%} |", flush=True)
    print("\n## T136: B -m share of last words by fill (line glyphs / page median), paragraph-final vs other\n\n| Fill | Final lines | -m | Other lines | -m | Ratio |\n|---|---:|---:|---:|---:|---:|")
    pages = {}
    for lg, pg, w, st, en in Z:
        if lg == "B": pages.setdefault(pg, []).append((sum(map(len, w)), w, en))
    rows = []
    for ls in pages.values():
        med = statistics.median(g for g, _, _ in ls)
        rows += [(g / med, w, en) for g, w, en in ls]
    for lab, lo, hi in (("< 0.8", 0, 0.8), ("0.8-1.0", 0.8, 1.0), ("> 1.0", 1.0, 99)):
        f = [w for fl, w, en in rows if en and lo <= fl < hi]; o = [w for fl, w, en in rows if not en and lo <= fl < hi]
        a = sum(w[-1][-1] == "m" for w in f) / max(1, len(f)); b = sum(w[-1][-1] == "m" for w in o) / max(1, len(o))
        print(f"| {lab} | {len(f):,} | {a:.1%} | {len(o):,} | {b:.1%} | {a / b if b else float('nan'):.2f} |")
    print("\n## T137: adjacent lines whose words at position k share the first glyph\n\n| Language | Position | Real | Shuffled | Ratio | Lower-tail p |\n|---|---:|---:|---:|---:|---:|")
    for L in "AB":
        pl = [ls for ls in (mx.lines([p]) for p in mx.voynich_text(L)) if len(ls) >= 4]
        for k in range(4):
            def rate(p):
                h = t = 0
                for ls in p:
                    for a, b in zip(ls, ls[1:]):
                        if len(a) > k and len(b) > k: t += 1; h += a[k][0] == b[k][0]
                return h / t
            real = rate(pl); rnd = random.Random(k); sh = [rate([rnd.sample(ls, len(ls)) for ls in pl]) for _ in range(200)]
            m = sum(sh) / 200; p = (1 + sum(s <= real for s in sh)) / 201
            print(f"| {L} | {k + 1} | {real:.1%} | {m:.1%} | {real / m:.2f} | {p:.3f} |")
