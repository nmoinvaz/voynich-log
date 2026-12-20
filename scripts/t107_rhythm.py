"""T107: integer durations 0-4 per glyph that make word totals most even (lowest CV).
Usage: t107_rhythm.py REPO BIBLES WORK DL"""
import random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

def fit(words, restarts=20, seed=0):
    types = Counter(tuple(w) for w in words if w); syms = sorted({g for t in types for g in t})
    occ = {g: [] for g in syms}
    T = list(types)
    for i, t in enumerate(T):
        for g, c in Counter(t).items(): occ[g].append((i, c))
    wt = [types[t] for t in T]; N = sum(wt); best = (9e9, None)
    rnd = random.Random(seed)
    for _ in range(restarts):
        d = {g: rnd.randint(0, 4) for g in syms}
        tot = [sum(d[g] for g in t) for t in T]
        s1 = sum(w * x for w, x in zip(wt, tot)); s2 = sum(w * x * x for w, x in zip(wt, tot))
        def cv(s1, s2):
            m = s1 / N
            return 9e9 if m < 1 else max(s2 / N - m * m, 0) ** .5 / m
        cur, improved = cv(s1, s2), True
        while improved:
            improved = False
            for g in syms:
                for v in range(5):
                    dv = v - d[g]
                    if not dv: continue
                    a1 = s1 + sum(wt[i] * c * dv for i, c in occ[g])
                    a2 = s2 + sum(wt[i] * ((tot[i] + c * dv) ** 2 - tot[i] ** 2) for i, c in occ[g])
                    if cv(a1, a2) < cur - 1e-12:
                        for i, c in occ[g]: tot[i] += c * dv
                        s1, s2, d[g], cur, improved = a1, a2, v, cv(a1, a2), True
        if cur < best[0]: best = (cur, dict(d))
    return best

def measures(n=20000, seed=1):
    r = random.Random(seed); signs = {1: "ABC", 2: "DEF", 3: "GHJ", 4: "KLM"}; out = []
    for _ in range(n):
        left, w = 4, []
        while left:
            k = r.choice([x for x in signs if x <= left]); w.append(r.choice(signs[k])); left -= k
            if r.random() < 0.3: w.append(r.choice("xz"))
        if r.random() < 0.05: w[r.randrange(len(w))] = r.choice("ABCDEFGHJKLMxz")
        out.append(w)
    return out

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    texts = {"Synthetic 4-beat measures (control)": measures(),
             "Voynich A": [vx.glyphs(w) for w in vx.voynich("A")], "Voynich B": [vx.glyphs(w) for w in vx.voynich("B")],
             "Timm generator": [vx.glyphs(w) for w in vx.timm()]}
    for n in ("Latin", "Italian", "German"): texts[n] = [list(w) for w in vx.bible(n)[:30000]]
    print("| Text | Words | Plain length CV | Best duration CV | Durations |\n|---|---:|---:|---:|---|")
    for n, ws in texts.items():
        L = [len(w) for w in ws]; m = sum(L) / len(L); cv0 = (sum((x - m) ** 2 for x in L) / len(L)) ** .5 / m
        cv, d = fit(ws)
        ds = " ".join(f"{g}{v}" for g, v in sorted(d.items(), key=lambda x: -x[1]) if v)
        print(f"| {n} | {len(ws):,} | {cv0:.3f} | {cv:.3f} | {ds[:80]} |", flush=True)
