"""T1145: why C3 shuffle 9 differs between the replay and T457. Usage: python -I -B t1145_c3_diag.py SCRIPTS DL OLD_TOPICS NEW_TOPICS"""
import json, random, sys, warnings
from pathlib import Path
SCRIPTS, DL, OLD, NEW = map(Path, sys.argv[1:5])
sys.path.insert(0, str(SCRIPTS))
import numpy as np  # noqa: E402
from sklearn.decomposition import NMF  # noqa: E402
from sklearn.feature_extraction.text import TfidfVectorizer  # noqa: E402
from sklearn.metrics import adjusted_rand_score as ari  # noqa: E402
import t457_topics as T  # noqa: E402
warnings.simplefilter("ignore")

P = T.Pages(DL / "t457_topic/repo")
old, new = ([np.array(list(map(int, s))) for s in json.loads(f.read_text())] for f in (OLD, NEW))
G = P.labels["hand x section"]
allw = sum(P.words, [])
for s in range(20):
    if not np.array_equal(old[s], new[s]):
        print("shuffle", s, "differs on pages:", int((old[s] != new[s]).sum()), "ARI old vs new topics", round(ari(old[s], new[s]), 4),
              "ARI old", round(ari(G, old[s]), 4), "new", round(ari(G, new[s]), 4))
it = iter(random.Random("t457 shuffle 9").sample(allw, len(allw)))
text = P.pour([[next(it) for _ in range(n)] for n in P.size])
X = TfidfVectorizer(max_df=.95, min_df=2).fit_transform([" ".join(" ".join(l) for l in page) if False else "".join(" ".join(l) for l in page) for page in text])


def topic(X, **kw):
    m = NMF(n_components=6, random_state=1, alpha=.1, l1_ratio=.5, init="nndsvd", **kw).fit(X)
    W = m.transform(X)
    sd = W.std(axis=0)
    return ((W - W.mean(axis=0)) / np.where(sd > 0, sd, 1)).argmax(axis=1), m.n_iter_


t, n = topic(X)
print("default max_iter=200: n_iter", n, "same as new:", np.array_equal(t, new[9]))
t2, _ = topic(X)
print("repeat gives same:", np.array_equal(t, t2))
for eps in (1e-12, 1e-10):
    Y = X.copy()
    Y.data = Y.data * (1 + eps * np.random.default_rng(0).standard_normal(len(Y.data)))
    tp, npert = topic(Y)
    print("perturbed data by", eps, "-> ARI vs unperturbed", round(ari(t, tp), 4), "ARI vs old", round(ari(old[9], tp), 4), "pages differing", int((tp != t).sum()))
tc, nc = topic(X, max_iter=20000)
print("max_iter=20000: n_iter", nc, "ARI vs new", round(ari(tc, new[9]), 4), "vs old", round(ari(tc, old[9]), 4))
for s in range(20):
    pass
print("share of 20 shuffles that hit n_iter=200:")
cnt = 0
for s in range(20):
    it = iter(random.Random(f"t457 shuffle {s}").sample(allw, len(allw)))
    tx = P.pour([[next(it) for _ in range(n)] for n in P.size])
    Xs = TfidfVectorizer(max_df=.95, min_df=2).fit_transform(["".join(" ".join(l) for l in page) for page in tx])
    cnt += topic(Xs)[1] >= 200
print(cnt, "of 20")
