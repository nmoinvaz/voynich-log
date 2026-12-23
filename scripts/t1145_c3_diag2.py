"""T1145: does a rounding-size change in the NMF start flip C3 shuffle 9 to T457's topics?
Usage: python -I -B t1145_c3_diag2.py SCRIPTS DL OLD_TOPICS"""
import json, random, sys, warnings
from pathlib import Path
SCRIPTS, DL, OLD = map(Path, sys.argv[1:4])
sys.path.insert(0, str(SCRIPTS))
import numpy as np  # noqa: E402
from sklearn.decomposition import NMF, _nmf  # noqa: E402
from sklearn.feature_extraction.text import TfidfVectorizer  # noqa: E402
from sklearn.metrics import adjusted_rand_score as ari  # noqa: E402
import t457_topics as T  # noqa: E402
warnings.simplefilter("ignore")

P = T.Pages(DL / "t457_topic/repo")
old = np.array(list(map(int, json.loads(OLD.read_text())[9])))
allw = sum(P.words, [])
it = iter(random.Random("t457 shuffle 9").sample(allw, len(allw)))
text = P.pour([[next(it) for _ in range(n)] for n in P.size])
X = TfidfVectorizer(max_df=.95, min_df=2).fit_transform(["".join(" ".join(l) for l in page) for page in text])
W0, H0 = _nmf._initialize_nmf(X, 6, init="nndsvd", random_state=1)


def topic(W0, H0):
    m = NMF(n_components=6, alpha=.1, l1_ratio=.5, init="custom").fit(X, W=W0.copy(), H=H0.copy())
    W = m.transform(X)
    sd = W.std(axis=0)
    return ((W - W.mean(axis=0)) / np.where(sd > 0, sd, 1)).argmax(axis=1)


base = topic(W0, H0)
print("custom start equals nndsvd run: ARI vs old", round(ari(base, old), 4))
rng = np.random.default_rng(0)
for eps in (1e-16, 1e-15, 1e-14, 1e-12, 1e-10):
    hits = []
    for _ in range(20):
        t = topic(W0 * (1 + eps * rng.standard_normal(W0.shape)), H0 * (1 + eps * rng.standard_normal(H0.shape)))
        hits.append(round(ari(t, old), 4))
    print(f"start perturbed by {eps:g}: ARI vs old over 20 draws", sorted(set(hits)))
