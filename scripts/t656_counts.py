"""T656 step 1: pages, labels and page pairs per kind, before any cosine is computed.
Usage: python -I -B t656_counts.py SCRIPTS DATA MAP_REPO T457_OUT OUTDIR  (T457_OUT unused, as in the other t656 scripts)"""
import collections, sys
from pathlib import Path
SCRIPTS, DATA, REPO, _, OUT = map(Path, sys.argv[1:6])
sys.path.insert(0, str(SCRIPTS))
import t656_vocab as V  # noqa: E402



def movable(P):
    """For each null: the strata holding more than one value of the shuffled label, with their pages per value."""
    out = {}
    for which, fixed in (("section", "hand"), ("hand", "section")):
        groups = collections.defaultdict(collections.Counter)
        for f, lg, t, v in zip(P.labels[fixed], P.labels["language"], P.labels["tercile"], P.labels[which]):
            groups[f"{fixed} {f}, language {lg}, tercile {t}"][v] += 1
        mixed = {k: dict(sorted(v.items())) for k, v in sorted(groups.items()) if len(v) > 1}
        out[f"{which} shuffled"] = {"pages in these strata": sum(sum(v.values()) for v in mixed.values()), "strata": mixed}
    return out


out = {}
for variant in V.FILES:
    P = V.Pages(DATA, REPO, variant)
    c = P.counts()
    grid = collections.Counter(zip(P.labels["hand"], P.labels["section"]))
    out[variant] = {"pages": len(P.pages), "words": int(P.size.sum()), "cross-quire pairs": len(P.i), "dropped": P.dropped,
                    "pages by hand x section": {f"{h} {s}": n for (h, s), n in sorted(grid.items())},
                    "pages by language": dict(sorted(collections.Counter(P.labels["language"]).items())),
                    "tercile cuts (words)": [int(P.size[[t == str(k) for t in P.labels["tercile"]]].max()) for k in range(2)],
                    "kinds": c, "testable": V.testable(c), "strata where the shuffled label varies": movable(P)}
    for k in V.KINDS:
        print(variant, k, c[k]["pairs"], c[k]["pages"])
V.save(OUT / "counts.json", out)
