"""T457: the topic pipeline of Sterneck, Polish and Bowern (arXiv 2107.02858), rewritten from its description and released tables.
Library for t457_controls.py and t457_score.py. Needs scikit-learn < 1.2 (Python 3.10). Plan: results/t457/plan.md."""
import csv, hashlib, json, re, warnings
from pathlib import Path
import numpy as np
from sklearn.decomposition import NMF
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import adjusted_rand_score

warnings.filterwarnings("ignore", category=FutureWarning)
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
ROW = re.compile(r"<(f[^.>]*)\.[^>]*;H>\s+(\S.*)")
NOTE = r"\{[^{}]+\}"


def takahashi(path):
    """Pages in file order: {folio: [line, ...]}, each line a list of words, by the published cleaning steps."""
    pages = {}
    for raw in Path(path).read_text(encoding="latin-1").splitlines():
        m = ROW.match(raw)
        if not m or re.search(r"\{&[\d.]+\}", m[2]):
            continue
        s = re.sub("[!%]", "", m[2])
        s = re.sub(rf"(?:[-=]?{NOTE}){{0,3}}[-=]?\s*$", "", s)
        s = re.sub(rf"^(?:{NOTE}){{1,2}}", "", s)
        s = re.sub(NOTE, "", re.sub(rf"[-=]{NOTE}", ".", s))
        pages.setdefault(m[1], []).append([w for w in s.split(".") if w])
    return pages


def released(repo, table="nmf-notebooks/nmf_out/nmf_6_map.csv"):
    return list(csv.DictReader(open(Path(repo) / table, encoding="utf-8")))


class Pages:
    """The page skeleton (words per line) and the labels of each page."""

    def __init__(self, repo):
        self.lines = takahashi(Path(repo) / "data/text16e6.evt")
        self.rows = released(repo)
        self.folios = [r["folio"] for r in self.rows]
        assert list(self.lines) == self.folios
        self.words = [sum(self.lines[f], []) for f in self.folios]
        self.shape = [[len(l) for l in self.lines[f]] for f in self.folios]
        self.size = [sum(s) for s in self.shape]
        self.labels = {"hand x section": [f"{r['hand']} {r['topic']}" for r in self.rows]}
        for name, col in (("hand", "hand"), ("section", "topic"), ("language", "language"), ("quire", "quire")):
            self.labels[name] = [r[col] for r in self.rows]
        self.batch = [(r["quire"], r["hand"]) for r in self.rows]
        self.released = np.array([int(r["topic_nmf"]) for r in self.rows])

    def pour(self, pages):
        """Lay each page's words into the manuscript page's own lines."""
        out = []
        for shape, words in zip(self.shape, pages, strict=True):
            assert len(words) == sum(shape)
            it = iter(words)
            out.append([[next(it) for _ in range(n)] for n in shape])
        return out


def topics(text, k=6, join=""):
    """Topic of each page. `join` is what the published code puts between a page's lines: nothing."""
    docs = [join.join(" ".join(l) for l in page) for page in text]
    X = TfidfVectorizer(max_df=.95, min_df=2).fit_transform(docs)
    W = NMF(n_components=k, random_state=1, alpha=.1, l1_ratio=.5, init="nndsvd").fit(X).transform(X)
    sd = W.std(axis=0)
    return ((W - W.mean(axis=0)) / np.where(sd > 0, sd, 1)).argmax(axis=1)


def codes(xs):
    seen = {}
    return np.array([seen.setdefault(x, len(seen)) for x in xs])


def pairs(n):
    return n * (n - 1) / 2


def quire_null(topic, labels, quires, orders, seed):
    """ARI of the fixed topics against the labels with whole quires in random order."""
    y, t = codes(labels), codes(topic)
    q = codes(quires)
    blocks = [np.flatnonzero(q == b) for b in range(q.max() + 1)]
    assert all((np.diff(b) == 1).all() for b in blocks)
    rng, K = np.random.default_rng(seed), t.max() + 1
    n = len(y)
    a, b = pairs(np.bincount(y)).sum(), pairs(np.bincount(t)).sum()
    e = a * b / pairs(n)
    out = np.empty(orders)
    for i in range(orders):
        z = y[np.concatenate([blocks[j] for j in rng.permutation(len(blocks))])]
        out[i] = (pairs(np.bincount(z * K + t)).sum() - e) / ((a + b) / 2 - e)
    return out


def score(text, P, orders, seed, join=""):
    t = topics(text, join=join)
    r = {name: adjusted_rand_score(y, t) for name, y in P.labels.items()}
    if orders:
        null = quire_null(t, P.labels["hand x section"], P.labels["quire"], orders, seed)
        obs = r["hand x section"]
        r["null"] = {"mean": null.mean(), "q95": np.quantile(null, .95), "max": null.max(),
                     "p": (1 + (null >= obs - 1e-12).sum()) / (1 + orders)}
    r["topic_sizes"] = sorted(np.bincount(t, minlength=6).tolist(), reverse=True)
    return r, t


def clean(x):
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    return round(float(x), 4) if isinstance(x, (float, np.floating)) else int(x) if isinstance(x, np.integer) else x


def jsonl(text):
    """One JSON list per manuscript line: words as lists of glyphs."""
    return "".join(json.dumps([GLYPH.findall(w) for w in l], separators=(",", ":")) + "\n" for page in text for l in page)


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()
