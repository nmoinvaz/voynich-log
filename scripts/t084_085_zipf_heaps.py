"""T084: Zipf slope (ranks 10-1,000). T085: Heaps exponent (1k-20k tokens). Usage: t084_085_zipf_heaps.py REPO BIBLES WORK DL"""
import math, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

def slope(xs, ys):
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)

def zipf(w):
    f = sorted(Counter(w[:10000]).values(), reverse=True)[9:1000]
    return slope([math.log(r) for r in range(10, 10 + len(f))], [math.log(x) for x in f])

def heaps(w):
    seen, xs, ys = set(), [], []
    for i, x in enumerate(w[:20000], 1):
        seen.add(x)
        if i >= 1000 and i % 500 == 0: xs.append(math.log(i)); ys.append(math.log(len(seen)))
    return slope(xs, ys)

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    T = {"Voynich A": vx.voynich("A"), "Voynich B": vx.voynich("B"), "Timm generator": vx.timm()}
    for n in vx.LANGS5: T[n] = vx.bible(n)[:30000]
    print("| Text | Tokens | Zipf slope (ranks 10-1,000) | Heaps exponent |\n|---|---:|---:|---:|"); R = {}
    for n, w in T.items(): R[n] = (zipf(w), heaps(w)); print(f"| {n} | {len(w):,} | {R[n][0]:.3f} | {R[n][1]:.3f} |")
    for i, (k, tol) in enumerate((("Zipf slope", 0.05), ("Heaps exponent", 0.03))):
        lv = [R[n][i] for n in vx.LANGS5]; lo, hi = min(lv), max(lv); t = R["Timm generator"][i]
        for L in "AB":
            v = R[f"Voynich {L}"][i]
            print(f"{k} Voynich {L} {v:.3f}: language range [{lo:.3f}, {hi:.3f}] -> {lo <= v <= hi}; generator-like (within {tol} of Timm {t:.3f}, outside) -> {abs(v - t) <= tol and not lo <= v <= hi}")
