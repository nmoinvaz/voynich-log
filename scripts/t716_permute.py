"""Post hoc: T when the real final words are dealt out again among the final lines. Writes permute.json and .md.

argv: REPO BIBLES SCRIPTS DL
"""
from pathlib import Path
from random import Random
from statistics import fmean
import json
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t716_observed as obs
import t716_room as R


def permute(text):
    rows = text["rows"]
    last = [r["sizes"][-1] for r in rows]
    rest = np.array([fmean(r["sizes"][:-1]) for r in rows])
    without = np.array([r["count"] - r["sizes"][-1] for r in rows])
    width = np.array([r["width"] for r in rows])
    before = 1 - (without - 1) / width

    def both(words):
        d = (words - rest) / text["sd"]
        return R.contrast(d, 1 - (without + words) / width), R.contrast(d, before)

    observed = both(np.array(last))
    rng, deals = Random(3716), []
    for _ in range(2000):
        deals.append(both(np.array(rng.sample(last, len(last)))))
    out = dict(key=text["key"])
    for i, name in enumerate(("room", "before")):
        values = np.array([x[i] for x in deals])
        out[name] = dict(t=float(observed[i]), null=float(values.mean()), low=float(np.quantile(values, .025)),
                         high=float(np.quantile(values, .975)),
                         at_or_above=float((values >= observed[i] - 1e-12).mean()))
    return out


def main(repo, dl):
    results = [permute(t) for t in (*R.voynich(repo, dl), *R.manuscripts(dl))]
    record = {r["key"]: r for r in json.loads((obs.OUT / "observed.json").read_text())}
    assert all(abs(r[n]["t"] - record[r["key"]][n]["t"]) < 1e-12 for r in results for n in ("room", "before"))
    (obs.OUT / "permute.json").write_text(json.dumps(results, indent=1) + "\n")
    md = ["# T716: real final words dealt out again (post hoc)", ""]
    for name, title in (("room", "Room as registered"), ("before", "Room before the last word")):
        md += [f"## {title}", ""]
        md += obs.table(["Text", "Observed T", "Dealt mean", "2.5%", "97.5%", "Deals at or above observed"],
                        [[r["key"], *(f"{r[name][k]:+.3f}" for k in ("t", "null", "low", "high")),
                          f"{r[name]['at_or_above']:.1%}"] for r in results])
    (obs.OUT / "permute.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[4]))
