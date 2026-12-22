"""T656: do pages by one hand in one section share words across quires? Library for the t656_* scripts.
Pages and labels, the four pair kinds, T457's TF-IDF cosine and the stratified label nulls. Plan: results/t656/plan.md.
Needs scikit-learn < 1.2 (Python 3.10), as T457."""
import csv, json, re
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

FILES = {"ZL": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
MAP = "nmf-notebooks/nmf_out/nmf_6_map.csv"
ALIAS = {"f101r": "f101r1", "f101v": "f101v2"}  # same leaves; the released map keeps Takahashi's names
MIN_WORDS = 50
KINDS = ("S", "H", "X", "U")
NAMES = {"S": "same hand, same section", "H": "same hand, other section", "X": "other hand, same section",
         "U": "other hand, other section"}
TESTS = {"S-H": ("S", "H", "section"), "S-X": ("S", "X", "hand"), "H-U": ("H", "U", "hand")}
MIN_PAIRS = 200


def ivtff(path):
    """Page headers and every page's words over all loci, cleaned as t130_133.zl_lines cleans paragraph lines."""
    hdr, words = {}, {}
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h:
            hdr[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&/!]?[A-Z]\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2]).replace("<->", ".")
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        words.setdefault(m[1], []).extend(x for x in t.split(".") if re.fullmatch(r"[a-z]+", x))
    return hdr, words


def codes(xs):
    seen = {}
    return np.array([seen.setdefault(x, len(seen)) for x in xs])


class Pages:
    """Pages with at least 50 words and a hand in the released map, with their labels as strings and codes."""

    def __init__(self, data, map_repo, variant="ZL"):
        hdr, words = ivtff(Path(data) / FILES[variant])
        rel = {r["folio"]: r for r in csv.DictReader(open(Path(map_repo) / MAP, encoding="utf-8"))}
        self.variant = variant
        self.pages = [p for p in hdr if len(words.get(p, [])) >= MIN_WORDS and ALIAS.get(p, p) in rel]
        self.dropped = {"under 50 words": [p for p in hdr if len(words.get(p, [])) < MIN_WORDS],
                        "no hand in the map": [p for p in hdr if len(words.get(p, [])) >= MIN_WORDS and ALIAS.get(p, p) not in rel]}
        self.words = [words[p] for p in self.pages]
        self.size = np.array([len(w) for w in self.words])
        rank = np.empty(len(self.size), int)
        rank[np.argsort(self.size, kind="stable")] = np.arange(len(self.size))
        self.labels = {"hand": [rel[ALIAS.get(p, p)]["hand"] for p in self.pages],
                       "section": [hdr[p]["I"] for p in self.pages],
                       "quire": [hdr[p]["Q"] for p in self.pages],
                       "language": [hdr[p].get("L", "-") for p in self.pages],
                       "tercile": [str(r * 3 // len(rank)) for r in rank]}
        self.code = {k: codes(v) for k, v in self.labels.items()}
        self.i, self.j = np.triu_indices(len(self.pages), 1)
        cross = self.code["quire"][self.i] != self.code["quire"][self.j]
        self.i, self.j = self.i[cross], self.j[cross]

    def kinds(self, hand=None, section=None):
        hand = self.code["hand"] if hand is None else hand
        section = self.code["section"] if section is None else section
        sh, ss = hand[self.i] == hand[self.j], section[self.i] == section[self.j]
        return {"S": sh & ss, "H": sh & ~ss, "X": ~sh & ss, "U": ~sh & ~ss}

    def counts(self):
        k = self.kinds()
        out = {}
        for name, m in k.items():
            pages = np.union1d(self.i[m], self.j[m])
            out[name] = {"pairs": int(m.sum()), "pages": len(pages),
                         "pairs by hand": dict(sorted(_tally(self.labels["hand"], self.i[m], self.j[m]).items())),
                         "pairs by section": dict(sorted(_tally(self.labels["section"], self.i[m], self.j[m]).items()))}
        return out


def _tally(lab, i, j):
    out = {}
    for a, b in zip(i, j):
        key = lab[a] if lab[a] == lab[b] else "/".join(sorted((lab[a], lab[b])))
        out[key] = out.get(key, 0) + 1
    return out


def cosines(pages):
    """T457's measure (t457_diagnose.shared): TF-IDF over whole pages, cosine of every pair."""
    X = TfidfVectorizer(max_df=.95, min_df=2).fit_transform([" ".join(w) for w in pages])
    return (X @ X.T).toarray()


def means(P, C):
    c = C[P.i, P.j]
    return {k: float(c[m].mean()) for k, m in P.kinds().items()}


def shuffles(labels, strata, draws, rng):
    """draws x pages: the labels permuted inside each stratum."""
    out = np.tile(labels, (draws, 1))
    for s in np.unique(strata):
        idx = np.flatnonzero(strata == s)
        if len(idx) > 1:
            out[:, idx] = rng.permuted(out[:, idx], axis=1)
    return out


def null(P, C, which, draws, seed, labels=None, chunk=500):
    """Observed gaps and their nulls. which='section': sections shuffled within hand x language x tercile, gap S-H.
    which='hand': hands shuffled within section x language x tercile, gaps S-X and H-U. `labels` replaces the real codes.
    Each gap compares the pairs that agree on the shuffled label with those that do not, inside a fixed set of pairs."""
    lab = dict(P.code, **(labels or {}))
    c = C[P.i, P.j]
    fixed = "hand" if which == "section" else "section"
    agree = lab[fixed][P.i] == lab[fixed][P.j]
    subsets = {"S-H": agree} if which == "section" else {"S-X": agree, "H-U": ~agree}
    strata = codes(list(zip(lab[fixed], P.code["language"], P.code["tercile"])))
    rng = np.random.default_rng(seed)
    res = {}
    for t, sub in subsets.items():
        i, j, cs = P.i[sub], P.j[sub], c[sub]
        same = lab[which][i] == lab[which][j]
        res[t] = {"observed": float(cs[same].mean() - cs[~same].mean()), "pairs": [int(same.sum()), int((~same).sum())]}
    z = {t: [] for t in subsets}
    for start in range(0, draws, chunk):
        L = shuffles(lab[which], strata, min(chunk, draws - start), rng)
        for t, sub in subsets.items():
            i, j, cs = P.i[sub], P.j[sub], c[sub]
            same = (L[:, i] == L[:, j]).astype(np.float64)
            na, sa = same.sum(1), same @ cs
            with np.errstate(invalid="ignore", divide="ignore"):
                z[t].append(sa / na - (cs.sum() - sa) / (len(cs) - na))
    for t in subsets:
        d, obs = np.concatenate(z[t]), res[t]["observed"]
        res[t].update({"null mean": float(np.nanmean(d)), "null q99": float(np.nanquantile(d, .99)),
                       "p": float((1 + (d >= obs - 1e-12).sum()) / (1 + draws)), "undefined draws": int(np.isnan(d).sum())})
    return res


def testable(counts):
    return {t: counts[a]["pairs"] >= MIN_PAIRS and counts[b]["pairs"] >= MIN_PAIRS for t, (a, b, _) in TESTS.items()}


def verdict(p, ok):
    """p: one-sided p of each gap; ok: which gaps are testable. Rule from issue #265."""
    if not any(ok.values()):
        return "untestable"
    topic = [t for t in ("S-H", "S-X") if ok[t]]
    if topic and all(p[t] < .01 for t in topic):
        return "topic"
    if ok["H-U"] and p["H-U"] < .01 and (not ok["S-H"] or p["S-H"] > .05):
        return "hand stock"
    return "mixed"


def clean(x):
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    if isinstance(x, (float, np.floating)):
        return float(f"{float(x):.6g}")
    return int(x) if isinstance(x, np.integer) else x


def save(path, obj):
    Path(path).write_text(json.dumps(clean(obj), indent=1) + "\n")
