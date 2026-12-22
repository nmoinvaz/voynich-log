"""T457, exploratory (written after C4 and C5 failed): why do texts with real topics score low?
Splits each miss into two kinds: a group of pages spread over several topics, or one topic holding several groups. Then measures how
much vocabulary pages share (mean TF-IDF cosine) at growing distance, and what ARI ideal clusters would reach.
Usage: python -I -B t457_diagnose.py SCRIPTS DL OUTDIR"""
import json, sys
from pathlib import Path
SCRIPTS, DL, OUT = map(Path, sys.argv[1:4])
sys.path.insert(0, str(SCRIPTS))
import numpy as np  # noqa: E402
from sklearn.feature_extraction.text import TfidfVectorizer  # noqa: E402
from scipy.stats import mannwhitneyu  # noqa: E402
from sklearn.metrics import completeness_score, homogeneity_score  # noqa: E402
import t457_topics as T  # noqa: E402

P = T.Pages(DL / "t457_topic/repo")
G = P.labels["hand x section"]
big = np.array([g == "1 botanical" for g in G])
size = np.array(P.size)


def row(t):
    n = np.bincount(t[big], minlength=6)
    other = np.bincount(t[~big], minlength=6)
    top = n.argmax()
    return {"homogeneity": homogeneity_score(G, t), "completeness": completeness_score(G, t),
            "hand 1 herbal pages in its main topic": n[top] / big.sum(), "other pages in that topic": other[top] / (~big).sum(),
            "dead topics": int((np.bincount(t, minlength=6) == 0).sum()),
            "topic explained by page length": T.adjusted_rand_score(np.digitize(size, np.quantile(size, [.2, .4, .6, .8])), t)}


sets = {"Voynich": [P.released]}
for f in OUT.glob("topics_C*.json"):
    sets[f.stem[7:]] = [np.array(list(map(int, s))) for s in json.loads(f.read_text())]
for f in OUT.glob("score_*.json"):
    d = json.loads(f.read_text())
    if "topics" in d:
        sets[f.stem[6:]] = [np.array(list(map(int, s))) for s in d["topics"]]
out = {}
for name, ts in sorted(sets.items()):
    rows = [row(t) for t in ts]
    out[name] = {k: float(np.median([r[k] for r in rows])) for k in rows[0]}


def shared(text):
    X = TfidfVectorizer(max_df=.95, min_df=2).fit_transform([" ".join(sum(p, [])) for p in text])
    C = (X @ X.T).toarray()
    g, q, b = T.codes(G), T.codes(P.labels["quire"]), T.codes(P.batch)
    i, j = np.triu_indices(len(G), 1)
    same = g[i] == g[j]
    kinds = {"same batch": b[i] == b[j], "same hand and section, other quire": same & (q[i] != q[j]),
             "same quire, other hand or section": ~same & (q[i] == q[j]), "nothing shared": ~same & (q[i] != q[j])}
    return {k: float(C[i[m], j[m]].mean()) for k, m in kinds.items()}


def paged(f):
    it = iter([["".join(w) for w in json.loads(l)] for l in f.read_text().splitlines()])
    return [[next(it) for _ in s] for s in P.shape]


out["shared vocabulary"] = {"Voynich": shared([P.lines[f] for f in P.folios]),
                                    **{f.name.split(".")[0]: shared(paged(f)) for f in sorted(OUT.glob("*_seed*.lines.jsonl"))}}
hand = T.codes(P.labels["hand"])
half = hand.copy()
half[np.flatnonzero(hand == hand[0])[::2]] = hand.max() + 1
out["ideal clusters"] = {"one topic per hand": T.adjusted_rand_score(G, hand), "same, hand 1 split evenly over two topics": T.adjusted_rand_score(G, half),
                         "one topic per hand x section": 1.0}
rng, q = np.random.default_rng(1), P.labels["quire"]
t = P.released
null = T.quire_null(t, G, q, 200, 5)
blocks = [np.flatnonzero(np.array(q) == b) for b in dict.fromkeys(q)]
rng = np.random.default_rng(5)
slow = [T.adjusted_rand_score(np.array(G)[np.concatenate([blocks[j] for j in rng.permutation(len(blocks))])], t) for _ in range(200)]
out["null code equals scikit-learn on 200 orders"] = bool(np.allclose(null, slow))
d, dx = ([r["hand x section"] for r in json.loads((OUT / f"score_{a}.json").read_text())["runs"]] for a in ("D", "DX"))
mw = mannwhitneyu(d, dx, alternative="two-sided")
out["D against DX"] = {"D higher, share of seed pairs": mw.statistic / 400, "Mann-Whitney p": mw.pvalue}
(OUT / "diagnose.json").write_text(json.dumps(T.clean(out), indent=1) + "\n")
print(json.dumps(T.clean(out), indent=1))
