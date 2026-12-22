"""T843 post hoc beside (not in the frozen plan, no verdict): is the size effect carried by lines or by words per line?
Same combined rho as T843, y = mean glyph length, x replaced by line count, then words per line."""
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import numpy as np, t843_menzerath as T
P = T.load(sys.argv[1]); rows = []
for r in T.READINGS:
    paras = P[r]; recs = []
    for p in paras:
        ws = [w for l in p["lines"] for w in l]
        if len(ws) >= T.MINW: recs.append((len(ws), len(p["lines"]), np.mean([T.glyphs(w) for w in ws]), f"{p['I']}|{p['L']}"))
    x = np.array([a[0] for a in recs], float); nl = np.array([a[1] for a in recs], float); y = np.array([a[2] for a in recs]); s = np.array([a[3] for a in recs])
    wpl = x / nl
    for name, v in (("words", x), ("lines", nl), ("words-per-line", wpl)):
        t = T.test(v, y, s, T.nrng(f"beside:{r}:{name}"))
        rows.append((r, name, t["n"], round(t["rho"], 4), round(t["p_neg"], 4)))
    # words partialled: rank-correlate y with lines inside bins of words-per-line tertile
    print(r, "corr(words, words-per-line) pooled:", round(T.rho_obs(x, wpl, s), 3), " corr(words, lines):", round(T.rho_obs(x, nl, s), 3))
print("reading,x,n,rho,p_neg"); [print(*map(str, q), sep=",") for q in rows]
