"""T656 controls, run before the manuscript is scored. Plan: results/t656/plan.md.
c1: T457's .123 and .092 from its own `shared` (verbatim) and from t656_vocab.cosines.
c2: planted section vocabulary, S > H.  c3: label permutations of the real pages.  c4: planted hand vocabulary.
Usage: python -I -B t656_controls.py SCRIPTS DATA MAP_REPO T457_OUT OUTDIR CONTROL [FIRST_SEED LAST_SEED]
Writes OUTDIR/controls/<control>_<seed>.json, one file per seed, so the seeds can run in parts."""
import ast, json, sys
from collections import Counter
from pathlib import Path
SCRIPTS, DATA, REPO, T457_OUT, OUT = map(Path, sys.argv[1:6])
WHAT = sys.argv[6]
SEEDS = range(int(sys.argv[7]), int(sys.argv[8]) + 1) if len(sys.argv) > 8 else [None]
sys.path.insert(0, str(SCRIPTS))
import numpy as np  # noqa: E402
from sklearn.feature_extraction.text import TfidfVectorizer  # noqa: E402
import t656_vocab as V  # noqa: E402

DRAWS, LIST, SHARE = 10_000, 20, .05
(OUT / "controls").mkdir(parents=True, exist_ok=True)


def c1(_):
    import t457_topics as T
    src = (SCRIPTS / "t457_diagnose.py").read_text()
    fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "shared")
    P = T.Pages(REPO)
    G = P.labels["hand x section"]
    ns = {"np": np, "TfidfVectorizer": TfidfVectorizer, "T": T, "P": P, "G": G}
    exec(compile(ast.Module([fn], []), "t457_diagnose.py", "exec"), ns)
    text = [P.lines[f] for f in P.folios]
    verbatim = ns["shared"](text)
    C = V.cosines([sum(p, []) for p in text])
    g, q = T.codes(G), T.codes(P.labels["quire"])
    i, j = np.triu_indices(len(G), 1)
    same, cross = g[i] == g[j], q[i] != q[j]
    ours = {"same hand and section, other quire": float(C[i, j][same & cross].mean()),
            "nothing shared": float(C[i, j][~same & cross].mean())}
    stored = json.loads((T457_OUT / "diagnose.json").read_text())["shared vocabulary"]["Voynich"]
    ok = all(abs(ours[k] - verbatim[k]) < 1e-12 and abs(round(verbatim[k], 4) - stored[k]) < 1e-9 for k in ours)
    return {"stored (4 decimals)": {k: stored[k] for k in ours}, "T457 shared, verbatim": {k: verbatim[k] for k in ours},
            "t656 cosines": ours, "pass": ok}


def plant(P, words, groups, targets, rng):
    """One list of LIST word types per group, disjoint; SHARE of the words on each target page replaced from its list."""
    n = Counter(w for ws in P.words for w in ws)
    pool = sorted(w for w, c in n.items() if 5 <= c <= 50 and len(w) >= 2)
    names = sorted(set(groups))
    pick = rng.choice(len(pool), LIST * len(names), replace=False)
    lists = {g: [pool[x] for x in pick[LIST * k:LIST * (k + 1)]] for k, g in enumerate(names)}
    out = [list(w) for w in words]
    for p in targets:
        for x in rng.choice(len(out[p]), round(SHARE * len(out[p])), replace=False):
            out[p][x] = lists[groups[p]][rng.integers(LIST)]
    return out


def c2(seed):
    k = P.kinds()
    targets = np.union1d(P.i[k["S"]], P.j[k["S"]])
    words = plant(P, P.words, P.labels["section"], targets, np.random.default_rng(100 + seed))
    C = V.cosines(words)
    r = V.null(P, C, "section", DRAWS, 1100 + seed)
    return {"seed": seed, "planted pages": len(targets), "means": V.means(P, C), **r, "pass": r["S-H"]["p"] < .01}


def c3(seed):
    fake_s = V.shuffles(P.code["section"], V.codes(list(zip(P.labels["hand"], P.labels["language"], P.labels["tercile"]))),
                        1, np.random.default_rng(200 + seed))[0]
    fake_h = V.shuffles(P.code["hand"], V.codes(list(zip(P.labels["section"], P.labels["language"], P.labels["tercile"]))),
                        1, np.random.default_rng(300 + seed))[0]
    r = {"seed": seed, "pages relabeled": {"section": int((fake_s != P.code["section"]).sum()), "hand": int((fake_h != P.code["hand"]).sum())}}
    r.update(V.null(P, REAL(), "section", DRAWS, 1200 + seed, labels={"section": fake_s}))
    r.update(V.null(P, REAL(), "hand", DRAWS, 1300 + seed, labels={"hand": fake_h}))
    r["p < .05"] = {t: r[t]["p"] < .05 for t in V.TESTS}
    return r


def c4(seed):
    words = plant(P, P.words, P.labels["hand"], range(len(P.pages)), np.random.default_rng(400 + seed))
    C = V.cosines(words)
    r = V.null(P, C, "hand", DRAWS, 1400 + seed)
    return {"seed": seed, "means": V.means(P, C), **r, "p < .01": {t: r[t]["p"] < .01 for t in r}}


_real = []


def REAL():
    if not _real:
        _real.append(V.cosines(P.words))
    return _real[0]


P = None if WHAT == "c1" else V.Pages(DATA, REPO, "ZL")
for s in SEEDS:
    res = {"c1": c1, "c2": c2, "c3": c3, "c4": c4}[WHAT](s)
    name = WHAT if s is None else f"{WHAT}_{s:02d}"
    V.save(OUT / "controls" / f"{name}.json", res)
    print(name, json.dumps(V.clean({k: v for k, v in res.items() if k not in ("means",)}))[:400], flush=True)
