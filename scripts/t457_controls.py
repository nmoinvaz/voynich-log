"""T457 controls C1, C3, C4 and C5 (C2 is in t457_batches.py). Plan: results/t457/plan.md.
Usage (with OMP_NUM_THREADS, OPENBLAS_NUM_THREADS and VECLIB_MAXIMUM_THREADS at 1):
uv run -q --no-project --python 3.10 --with 'scikit-learn<1.2' --with 'numpy<2' --with 'scipy==1.10.1' python -I -B t457_controls.py SCRIPTS DL OUTDIR"""
import json, random, sys
import xml.etree.ElementTree as ET
from pathlib import Path
SCRIPTS, DL, OUT = map(Path, sys.argv[1:4])
sys.path.insert(0, str(SCRIPTS))
import numpy as np, sklearn  # noqa: E402
from sklearn.metrics import adjusted_rand_score  # noqa: E402
import t457_topics as T  # noqa: E402

RUNS = 20


def summary(xs):
    return {"median": np.median(xs), "min": min(xs), "max": max(xs), "values": xs}


def books(dl):
    out = {}
    for div in ET.parse(dl / "bible/Latin.xml").getroot().iter("div"):
        if div.get("type") == "book":
            out[div.get("id")] = [w for s in div.iter("seg") for w in "".join(c if c.isalpha() else " " for c in (s.text or "").lower()).split()]
    return out


def poured(P, B, groups, seed, bag):
    """Give each group of pages its own book, long enough for it; `bag` shuffles the words inside the book."""
    rng = random.Random(f"t457 {seed} {bag}")
    need = {}
    for g, n in zip(groups, P.size):
        need[g] = need.get(g, 0) + n
    free, text = sorted(B), {}
    for g in sorted(need, key=lambda g: -need[g]):
        b = rng.choice([b for b in free if len(B[b]) >= need[g]])
        free.remove(b)
        ws = rng.sample(B[b], len(B[b])) if bag else B[b]
        text[g] = iter(ws)
    return P.pour([[next(text[g]) for _ in range(n)] for g, n in zip(groups, P.size)])


def runs(name, texts, P):
    """ARI of each text; its page topics go to topics_<name>.json."""
    got = [T.score(t, P, 0, 0) for t in texts]
    (OUT / f"topics_{name}.json").write_text(json.dumps(["".join(map(str, t)) for _, t in got], indent=0) + "\n")
    return [r["hand x section"] for r, _ in got]


def main():
    P, res = T.Pages(DL / "t457_topic/repo"), {"sklearn": sklearn.__version__, "numpy": np.__version__}
    res["pages"], res["words"], res["batches"] = len(P.folios), sum(P.size), len(set(P.batch))
    V = [P.lines[f] for f in P.folios]

    r, t = T.score(V, P, 0, 0)
    same = adjusted_rand_score(P.released, t)
    res["C1"] = {"ari": r, "against_released_topics": same, "equal_pages": int((t == P.released).sum()),
                 "differ": [[f, int(a), int(b)] for f, a, b in zip(P.folios, P.released, t) if a != b],
                 "released_ari": adjusted_rand_score(P.labels["hand x section"], P.released),
                 "pass": bool(abs(r["hand x section"] - .628) <= .02 and same >= .95)}
    print("C1", json.dumps(T.clean(res["C1"])), flush=True)
    if res["C1"]["pass"]:
        allw = sum(P.words, [])
        decks = [iter(random.Random(f"t457 shuffle {s}").sample(allw, len(allw))) for s in range(RUNS)]
        xs = runs("C3", [P.pour([[next(w) for _ in range(n)] for n in P.size]) for w in decks], P)
        res["C3"] = {**summary(xs), "pass": bool(np.median(xs) < .2)}
        print("C3", json.dumps(T.clean(res["C3"])), flush=True)
        B = books(DL)
        for name, groups, bag in (("C4", P.labels["hand x section"], False), ("C5", P.labels["hand"], True)):
            xs = runs(name, [poured(P, B, groups, s, bag) for s in range(RUNS)], P)
            res[name] = {**summary(xs), "pass": bool(np.median(xs) >= .6)}
            print(name, json.dumps(T.clean(res[name])), flush=True)
    (OUT / "controls.json").write_text(json.dumps(T.clean(res), indent=1) + "\n")


main()
