"""T243: are plaintext letters the differences between consecutive glyphs (running-sum code)?
Usage: t243_delta.py REPO BIBLES WORK DL"""
import math, random, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from scorecard import structure, words  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402

def H(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values() if v)

def initial(ws):
    c = Counter(w[0] for w in ws); n = sum(c.values()); top = [v / n for _, v in c.most_common(3)]
    return top[0], sum(top), H(c), c.most_common(3)

def rows(ws, n=200, reps=50, seed=5):
    succ = defaultdict(list); rnd = random.Random(seed)
    for w in ws:
        for a, b in zip(w, w[1:]): succ[a].append(b)
    out = {g: sum(H(Counter(rnd.sample(v, n))) for _ in range(reps)) / reps for g, v in succ.items() if len(v) >= n}
    return dict(sorted(out.items(), key=lambda x: x[1]))

def running_sum(ws):
    alph = sorted({c for w in ws for c in w}); idx = {c: i for i, c in enumerate(alph)}; n = len(alph); out = []
    for w in ws:
        s, g = 0, []
        for c in w: s = (s + idx[c]) % n; g.append(f"g{s}")
        out.append(tuple(g))
    return out

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); V = {L: structure(L) for L in "AB"}
    la = [tuple(clean(w)) for w in ("".join(x) for x in vx.bible("Latin")[30000:60000])]; la = [w for w in la if w]
    texts = {"Latin, plain": la, "Latin as a running sum (control)": running_sum(la), "Voynich A": words(V["A"]), "Voynich B": words(V["B"])}
    print("## T243: letters as differences between glyphs?\n\n### Premise: do words start alike?\n\n| Text | Top initial share | Top-3 share | Initial entropy (bits) | Top three |\n|---|---:|---:|---:|---|")
    for name in ("Latin, plain", "Voynich A", "Voynich B"):
        t1, t3, h, mc = initial(texts[name]); print(f"| {name} | {t1:.1%} | {t3:.1%} | {h:.2f} | {', '.join(''.join(g) for g, _ in mc)} |")
    print("\n### Test: spread of the next glyph after each glyph (entropy, bits; 200-token subsamples)\n\n| Text | Glyphs scored | Lowest | Median | Highest | Five lowest |\n|---|---:|---:|---:|---:|---|")
    R = {k: rows(v) for k, v in texts.items()}
    for k, r in R.items():
        v = list(r.values()); print(f"| {k} | {len(v)} | {v[0]:.2f} | {v[len(v) // 2]:.2f} | {v[-1]:.2f} | {', '.join(f'{g} {e:.2f}' for g, e in list(r.items())[:5])} |")
    cmin = min(R["Latin as a running sum (control)"].values())
    for L in "AB":
        vmin = min(R[f"Voynich {L}"].values()); verdict = "running-sum-like" if vmin >= cmin - .5 else ("refuted" if vmin < cmin - 1 else "undecided")
        print(f"\nVoynich {L}: lowest {vmin:.2f} vs control lowest {cmin:.2f} -> {verdict}")
    print()
