"""T045: boundary-glyph coupling and hapax share; does either separate Voynich (with languages) from Timm?
Usage: t045_separators.py REPO BIBLES WORK DL"""
import math, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

def mi(pairs):
    n = len(pairs); a = Counter(x for x, _ in pairs); b = Counter(y for _, y in pairs); ab = Counter(pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in ab.items())

def coupling(pgs, unit):
    def pairs(ps): return [(unit(p[i])[-1], unit(p[i + 1])[0]) for p in ps for i in range(len(p) - 1)]
    real = mi(pairs(pgs)); sh = sum(mi(pairs(vx.shuffle_within(pgs, s))) for s in range(5)) / 5
    return real, real - sh

def hapax(words, n=10000, reps=5):
    import random
    out = []
    for s in range(reps):
        st = random.Random(s).randrange(0, max(1, len(words) - n)); c = Counter(words[st:st + n])
        out.append(sum(1 for v in c.values() if v == 1) / n)
    return sum(out) / reps

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    texts = {"Voynich A": (vx.voynich_pages("A"), vx.glyphs), "Voynich B": (vx.voynich_pages("B"), vx.glyphs),
             "Timm generator": (vx.pages(vx.timm()), vx.glyphs)}
    for n in vx.LANGS5: texts[n] = (vx.pages(vx.bible(n)[:30000]), list)
    print("| Text | Edge MI (bits) | Edge MI excess over shuffle | Hapax share per 10k tokens |\n|---|---:|---:|---:|")
    res = {}
    for n, (pgs, unit) in texts.items():
        r, e = coupling(pgs, unit); h = hapax([w for p in pgs for w in p]); res[n] = (e, h)
        print(f"| {n} | {r:.3f} | {e:+.3f} | {h:.1%} |")
    for i, name in ((0, "edge MI excess"), (1, "hapax share")):
        lv = [res[n][i] for n in vx.LANGS5]; t = res["Timm generator"][i]; lo, hi = min(lv), max(lv)
        outside = not (lo <= t <= hi)
        side = [("lang side" if (abs(res[f'Voynich {L}'][i] - (lo + hi) / 2) < abs(res[f'Voynich {L}'][i] - t)) else "Timm side") for L in "AB"]
        print(f"{name}: languages {lo:.3f}-{hi:.3f}, Timm {t:.3f} (outside: {outside}); Voynich A {side[0]}, B {side[1]}")
