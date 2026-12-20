"""T224: greedy fit of which start and end glyphs adapt to neighbors (strip rules that maximize core-pair links).
Usage: t224_ends.py REPO BIBLES WORK DL"""
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from scorecard import structure, skeleton, wrap_into, words, mean_len  # noqa: E402
from t215_217_218 import Model4, pairs_in_lines  # noqa: E402

def core(w, S, E):
    w = list(w); k = 0
    while k < 2 and len(w) > 1 and w[0] in S: w.pop(0); k += 1
    k = 0
    while k < 2 and len(w) > 1 and w[-1] in E: w.pop(); k += 1
    return tuple(w)

def objective(pairs, S, E):
    cache = {}
    def c(w):
        if w not in cache: cache[w] = core(w, S, E)
        return cache[w]
    return mx.pair_excess([(c(a), c(b)) for a, b in pairs], reps=3)

def fit(T, min_gain=.002, max_rules=10):
    pairs = pairs_in_lines(T); ws = words(T); n = len(ws)
    st = [g for g, c in Counter(w[0] for w in ws).items() if c >= .01 * n]; en = [g for g, c in Counter(w[-1] for w in ws).items() if c >= .01 * n]
    S, E = set(), set(); cur = objective(pairs, S, E); base = cur; steps = []
    while len(steps) < max_rules:
        best = None
        for side, pool in (("start", st), ("end", en)):
            for g in pool:
                if g in (S if side == "start" else E): continue
                S2, E2 = (S | {g}, E) if side == "start" else (S, E | {g}); v = objective(pairs, S2, E2)
                if best is None or v > best[0]: best = (v, side, g)
        if best is None or best[0] - cur < min_gain: break
        cur, side, g = best; (S if side == "start" else E).add(g); steps.append((side, g, cur))
    cores = [core(w, S, E) for w in ws]
    return base, steps, S, E, len(set(ws)), len(set(cores)), sum(c != w for c, w in zip(cores, ws)) / n

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); V = {L: structure(L) for L in "AB"}; bib = Path(sys.argv[2])
    from t221_solver2 import full_bible
    bw = full_bible(bib); n = sum(len(ln) for pg in V["B"] for para in pg for ln in para)
    M = Model4(V["B"], bw[200000:200000 + n], 1); m4 = M.generate(3, 27)
    la = [tuple(w) for w in bw[:60000]]; lat = wrap_into(la, skeleton(V["B"]), mean_len(la[:20000]) / mean_len(words(V["B"])))
    tm = wrap_into([tuple(vx.glyphs(w)) for w in vx.timm()], skeleton(V["A"]), 1.0)
    print("## T224: which start and end glyphs adapt?\n")
    res = {}
    for name, T in [("Model 4 output (control: only first glyphs adapt)", m4), ("Latin wrapped (control: nothing adapts)", lat),
                    ("Timm generator", tm), ("Voynich A", V["A"]), ("Voynich B", V["B"])]:
        base, steps, S, E, nt, nc, ch = fit(T); res[name] = (base, steps, S, E)
        print(f"### {name}\n\nWord-pair MI excess {base:+.3f}; word types {nt:,} -> core types {nc:,}; tokens changed {ch:.0%}.\n")
        print("| Step | Rule | Core-pair MI excess |\n|---:|---|---:|")
        for k, (side, g, v) in enumerate(steps, 1): print(f"| {k} | strip {g} at the {side} | {v:+.3f} |")
        tot = (steps[-1][2] if steps else base) - base
        print(f"\nTotal gain {tot:+.3f} bits. Start set {{{', '.join(sorted(S))}}}; end set {{{', '.join(sorted(E))}}}.\n", flush=True)
