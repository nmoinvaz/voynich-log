"""T262: T260 spikiness with 9 control seeds. T263: frequent planted trigger words and top-3 replication. Layout B.
Usage: t262_263.py REPO BIBLES WORK DL"""
import json, math, random, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from scorecard import structure, skeleton, words, mean_len  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t231_naibbe_hybrid import Naibbe  # noqa: E402
from t250_layout import setup  # noqa: E402
from t254_page_offset import HABITS  # noqa: E402
from t259_separation import streams  # noqa: E402
from t260_steps import generate, spikiness, Stats, CHUNK  # noqa: E402

def replication(pages, reps=200, b=24, min_n=8, k=3):
    st = Stats(pages); obs = []
    for pi, p in enumerate(pages):
        P = st.prefix(p)
        for t in range(b, len(p) - b - 1):
            r = st.R(P, t - b, t + 2, b)
            if r is not None: obs.append((pi, p[t], r))

    def X(rows):
        s = [defaultdict(list), defaultdict(list)]
        for pi, w, r in rows: s[pi % 2][w].append(r)
        ks = [w for w in s[0] if len(s[0][w]) >= min_n and len(s[1].get(w, [])) >= min_n]
        m = [{w: statistics.mean(s[h][w]) for w in ks} for h in (0, 1)]; out = 0
        for h in (0, 1):
            top = sorted(ks, key=lambda w: -m[h][w])[:k]; o = 1 - h; out += statistics.mean(m[o][w] for w in top) - statistics.mean(m[o].values())
        return out / 2, ks, m
    x, ks, m = X(obs); rnd = random.Random(6); byp = defaultdict(list)
    for o in obs: byp[o[0]].append(o)
    null = []
    for _ in range(reps):
        rows = []
        for pi, os in byp.items():
            rs = [o[2] for o in os]; rnd.shuffle(rs); rows += [(pi, o[1], v) for o, v in zip(os, rs)]
        null.append(X(rows)[0])
    top = sorted(ks, key=lambda w: -(m[0][w] + m[1][w]))[:5]
    return {"X": x, "p": (1 + sum(v >= x for v in null)) / (reps + 1), "types": len(ks), "top": [("".join(w), m[0][w], m[1][w]) for w in top]}

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, L = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), "B"; rd = Path(sys.argv[3]).parent / "results"
    V = structure(L); sk = skeleton(V); ratio = edge_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; Bt, Gm, S = cfg["beta"], cfg["gamma"], cfg["sigma"]; hab = HABITS[L]
    toks = setup(N, V, "German", bib, dl, L)
    T0, _ = generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V)); G = CHUNK * (mean_len(words(V)) + 1)
    pre, _ = generate(N, toks, sk, sc, ratio, Bt, Gm, S, 1, **hab); c = Counter(w for pg in pre for p in pg for l in p for w in l); n = sum(c.values())
    cand = sorted(w for w, k in c.items() if .002 <= k / n <= .01); rnd = random.Random(777); rnd.shuffle(cand); trig, share = set(), 0.0
    for w in cand:
        if share >= 1 / CHUNK: break
        trig.add(w); share += c[w] / n
    out = [f"### Layout B. Planted trigger words: {', '.join(''.join(w) for w in sorted(trig))} (share {share:.2%})\n", "#### T262: spikiness with 9 control seeds\n",
           "| Text | Pairs | Mean excess m | Spikiness K | SE | State changes (mean) |\n|---|---:|---:|---:|---:|---:|"]
    sv = spikiness(streams(V)); out.append(f"| Voynich | {sv['pairs']} | {sv['m']:.3f} | {sv['K']:.1f} | {sv['se']:.1f} | - |")
    sp = {}
    for mode in ("cdc", "ou"):
        pages, ch = [], []
        for seed in range(7, 16):
            T, k = generate(N, toks, sk, sc, ratio, Bt, Gm, S, seed, mode=mode, G=G, **hab); pages += streams(T); ch.append(k)
        sp[mode] = spikiness(pages); s = sp[mode]
        out.append(f"| {mode.upper()} | {s['pairs']} | {s['m']:.3f} | {s['K']:.1f} | {s['se']:.1f} | {statistics.mean(ch):.0f} |"); print(out[-1], file=sys.stderr, flush=True)
    z = (sp["cdc"]["K"] - sp["ou"]["K"]) / math.hypot(sp["cdc"]["se"], sp["ou"]["se"])
    zo = (sv["K"] - sp["ou"]["K"]) / math.hypot(sv["se"], sp["ou"]["se"]); zc = (sp["cdc"]["K"] - sv["K"]) / math.hypot(sv["se"], sp["cdc"]["se"])
    v = "step-like" if zo >= 2 and abs(zc) < 2 else "drift-like" if zc >= 2 and abs(zo) < 2 else "undecided"
    out.append(f"\n- Control z {z:.2f} -> {'PASS' if z >= 2 else 'FAIL'}; Voynich vs OU {zo:+.1f} SE, below CDC by {zc:.1f} SE -> {v if z >= 2 else 'no verdict'}\n")
    out += ["#### T263: top-3 trigger words replicated across odd and even pages\n", "| Text | Word types | X (replicated excess R) | p | Top words (mean R odd / even) |\n|---|---:|---:|---:|---|"]
    rv = replication(streams(V)); out.append(f"| Voynich | {rv['types']} | {rv['X']:+.3f} | {rv['p']:.3f} | {'; '.join(f'{w} {a:.2f}/{b:.2f}' for w, a, b in rv['top'])} |")
    xs = {}
    for mode in ("smooth", "ou", "word"):
        rs = []
        for seed in (7, 8, 9):
            T, _ = generate(N, toks, sk, sc, ratio, Bt, Gm, S, seed, mode=mode, trig=trig, **hab); rs.append(replication(streams(T), reps=50))
        xs[mode] = statistics.mean(r["X"] for r in rs); hit = sum(any(w == "".join(t) for t in trig for w, _, _ in r["top"]) for r in rs)
        out.append(f"| {mode.upper()} (seeds 7-9) | {rs[0]['types']} | {xs[mode]:+.3f} ({', '.join(f'{r['X']:+.3f}' for r in rs)}) | {statistics.mean(r['p'] for r in rs):.3f} | "
                   f"{'; '.join(f'{w} {a:.2f}/{b:.2f}' for w, a, b in rs[0]['top'])}{f' (planted word in top 5: {hit}/3)' if mode == 'word' else ''} |")
        print(out[-1], file=sys.stderr, flush=True)
    base = max(xs["ou"], xs["smooth"]); cg = xs["word"] - base; ex = rv["X"] - base
    v = "word-triggered" if ex >= .05 and rv["p"] < .05 else "no word trigger" if ex < .02 else "undecided"
    out.append(f"\n- Control X_WORD - base = {cg:+.3f} -> {'PASS' if cg >= .05 else 'FAIL'}; Voynich excess {ex:+.3f}, p {rv['p']:.3f} -> {v if cg >= .05 else 'no verdict'}")
    print("\n".join(out) + "\n")
