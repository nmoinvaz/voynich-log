"""T457, exploratory (written after C4 and C5 failed): why do texts with real topics score low?
Splits each miss into two kinds: a group of pages spread over several topics, or one topic holding several groups.
Usage: python -I -B t457_diagnose.py SCRIPTS DL OUTDIR"""
import json, sys
from pathlib import Path
SCRIPTS, DL, OUT = map(Path, sys.argv[1:4])
sys.path.insert(0, str(SCRIPTS))
import numpy as np  # noqa: E402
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
(OUT / "diagnose.json").write_text(json.dumps(T.clean(out), indent=1) + "\n")
print(json.dumps(T.clean(out), indent=1))
