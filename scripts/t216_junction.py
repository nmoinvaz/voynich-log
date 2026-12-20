"""T216: does the first glyph follow the previous word's ending within one stem?
Usage: t216_junction.py REPO BIBLES WORK DL"""
import math, random, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from scorecard import structure, skeleton, wrap_into, words, mean_len, mi  # noqa: E402
from t213_model3 import Junction  # noqa: E402

def tokens(T, initial=False):
    """(previous last glyph, first glyph, stem) for words with a previous word; initial=True uses line-initial words."""
    out = []
    for pg in T:
        for para in pg:
            for k, ln in enumerate(para):
                if initial:
                    if k and para[k - 1] and len(ln[0]) >= 2: out.append((para[k - 1][-1][-1], ln[0][0], ln[0][1:]))
                    continue
                for a, b in zip(ln, ln[1:]):
                    if len(b) >= 2: out.append((a[-1], b[0], b[1:]))
    return out

def cond_mi(tk, mins=20):
    by = defaultdict(list)
    for e, g, s in tk: by[s].append((e, g))
    keep = {s: v for s, v in by.items() if len(v) >= mins and len({g for _, g in v}) >= 2}
    n = sum(len(v) for v in keep.values())
    return sum(len(v) / n * mi(v) for v in keep.values()), keep, n

def test(tk, reps=500, seed=3):
    real, keep, n = cond_mi(tk); rnd = random.Random(seed); null = []
    for _ in range(reps):
        sh = []
        for s, v in keep.items():
            gs = [g for _, g in v]; rnd.shuffle(gs); sh += [(e, g, s) for (e, _), g in zip(v, gs)]
        null.append(cond_mi(sh)[0])
    m = sum(null) / reps; p = (1 + sum(x >= real for x in null)) / (reps + 1)
    sub = [(e, g, s) for e, g, s in tk if s in keep]; plain = mi([(e, g) for e, g, _ in sub])
    pe = [(e, g) for e, g, _ in sub]; rnd2 = random.Random(9); base = 0
    for _ in range(reps):
        gs = [g for _, g in pe]; rnd2.shuffle(gs); base += mi([(e, g) for (e, _), g in zip(pe, gs)])
    return real - m, p, plain - base / reps, len(keep), n

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); V = {L: structure(L) for L in "AB"}
    la = [tuple(w) for w in vx.bible("Latin")]; lat = wrap_into(la, skeleton(V["A"]), mean_len(la[:20000]) / mean_len(words(V["A"])))
    m3 = Junction(V["A"], "A").generate(2, 9)
    cases = [("Model 3 output (positive control)", m3), ("Latin wrapped (negative control)", lat), ("Voynich A", V["A"]), ("Voynich B", V["B"])]
    print("## T216: does the first glyph follow the previous word's ending within one stem?\n")
    print("| Text | Tokens | Stems used | Within-stem excess (bits) | p | Plain edge excess, same tokens | Within-stem share | Line-initial within-stem excess | p |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for name, T in cases:
        ex, p, pl, ns, n = test(tokens(T)); exi, pi, _, _, _ = test(tokens(T, initial=True))
        print(f"| {name} | {n:,} | {ns} | {ex:+.4f} | {p:.3f} | {pl:+.4f} | {ex / pl:.0%} | {exi:+.4f} | {pi:.3f} |")
    print()
