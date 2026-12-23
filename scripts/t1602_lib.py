"""T1602 loader, the four features and the leave-one-quire-out classifier (results/t1602/plan.md)."""
import hashlib
import re
from pathlib import Path

IVTFF = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
SHA = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
HEADER = re.compile(r"^<(f[^.>]+)>\s*(?:<!(.*)>)?")
LOCUS = re.compile(r"^<(f[^.>]+)\.[^>]*>\s*(.*)$")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")
FEATURES = ("ed", "eo", "cth", "so")
MIN_WORDS = 100


def words(text):
    text = re.sub(r"<->|<~>", ".", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "").replace("'", "")
    return [GLYPH.findall(w) for w in re.split(r"[.,\s]+", text) if w]


def features(page_words):
    counts = dict.fromkeys(FEATURES, 0)
    pairs = 0
    for word in page_words:
        counts["cth"] += word[0] == "cth"
        for pair in zip(word, word[1:]):
            pairs += 1
            name = "".join(pair)
            if name in ("ed", "eo", "so"):
                counts[name] += 1
    return [1000 * counts[f] / pairs for f in FEATURES]


def load():
    """Pages with at least MIN_WORDS words, in file order."""
    data = IVTFF.read_bytes()
    assert hashlib.sha256(data).hexdigest() == SHA
    pages = {}
    for line in data.decode("latin-1").splitlines():
        if line.startswith("#"):
            continue
        head = HEADER.match(line)
        if head:
            meta = dict(re.findall(r"\$(\w)=(\S+)", head.group(2) or ""))
            pages[head.group(1)] = {"name": head.group(1), "meta": meta, "words": []}
            continue
        locus = LOCUS.match(line)
        if locus:
            pages[locus.group(1)]["words"] += words(locus.group(2))
    return [{"name": p["name"], "I": p["meta"]["I"], "H": p["meta"]["H"], "L": p["meta"].get("L"),
             "Q": p["meta"]["Q"], "x": features(p["words"])}
            for p in pages.values() if len(p["words"]) >= MIN_WORDS]


def predict(xs, labels, quires):
    """Leave-one-quire-out nearest centroid; None where no class can be built."""
    out = [None] * len(xs)
    for quire in sorted(set(quires)):
        train = [i for i, q in enumerate(quires) if q != quire]
        if not train:
            continue
        columns = list(zip(*(xs[i] for i in train)))
        means = [sum(c) / len(c) for c in columns]
        sds = [(sum((v - m) ** 2 for v in c) / len(c)) ** 0.5 for c, m in zip(columns, means)]
        z = [[(v - m) / s if s else 0.0 for v, m, s in zip(x, means, sds)] for x in xs]
        centroids = {}
        for label in sorted({labels[i] for i in train}):
            rows = [z[i] for i in train if labels[i] == label]
            centroids[label] = [sum(c) / len(rows) for c in zip(*rows)]
        for i, q in enumerate(quires):
            if q == quire:
                out[i] = min(centroids, key=lambda k: sum((a - b) ** 2
                                                          for a, b in zip(z[i], centroids[k])))
    return out


def recalls(labels, predicted):
    return {k: (sum(p == k for t, p in zip(labels, predicted) if t == k), labels.count(k))
            for k in sorted(set(labels))}


def balanced(labels, predicted):
    r = recalls(labels, predicted)
    return sum(hit / n for hit, n in r.values()) / len(r)
