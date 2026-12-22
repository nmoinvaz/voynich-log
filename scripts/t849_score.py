"""Compare clear and drawing paragraphs after all calibrated controls pass."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t849_calibrate import (GROUPS, NAMES, OUT, PRIMARY, ROOT, base, frozen, prior, read,
                            require, rng, save)


def score(repo, dl):
    gate = read(OUT / "gate.csv")
    require([(r["reading"], r["group"], r["status"]) for r in gate] ==
            [(name, group, "pass") for name in NAMES for group in PRIMARY], "controls")
    tags = prior.panels()
    archive = frozen()
    summary, intervals, draws, boots, calls = [], [], [], [], []
    for name in NAMES:
        groups, inventory = prior.membership(repo, dl, name, tags, ordered=True)
        prior_rows = [list(r.values()) for r in read(ROOT / "t846/inventory.csv")
                      if r["reading"] == name]
        require([[str(x) for x in r] for r in inventory] == prior_rows, "T846 membership")
        samples, values = {}, {}
        for label in GROUPS:
            parts = groups[label]
            require([(s,p,a,b,sorted(v)) for s,p,a,b,v in parts] == archive[name, label],
                    "group changed")
            n = base.edges(parts)
            obs = base.observed(parts)
            expected = base.expectation(parts)
            reduction = 1 - obs / (n * expected)
            null = base.exchanges(parts, 9999, rng(name, label, 2, 0, 1))["pooled"]
            p = base.lower(null, obs)
            draws.extend([name, label, i+1, int(v)] for i, v in enumerate(null))
            summary.append([name, label, len({part[1] for part in parts}), len(parts), n, obs,
                            f"{obs/n:.7f}", f"{float(expected):.7f}", f"{float(reduction):.7f}",
                            int(sum(null <= obs)), int(sum(null == obs)), f"{p:.4f}"])
            if label in PRIMARY:
                samples[label] = prior.resample(parts, rng(name, label, 2, 0, 2))
                values[label] = p, reduction
        cr, dr = samples["clear"], samples["drawing"]
        clear_p, clear = values["clear"]
        draw_p, drawing = values["drawing"]
        low, high = np.percentile(cr, [2.5, 97.5])
        below, above = np.percentile(dr-cr, [2.5, 97.5])
        persistent = prior.detected(clear_p, clear)
        confined = draw_p <= .05 and high < .10 and below > 0
        require(not (persistent and confined), "conflicting decisions")
        call = "persistent" if persistent else "confined" if confined else "undecided"
        calls.append(call)
        measures = [clear, low, high, drawing-clear, below, above]
        intervals.append([name, *(f"{float(x):.7f}" for x in measures), call])
        boots.extend([name, i+1, f"{a:.10f}", f"{b:.10f}", f"{b-a:.10f}"]
                     for i,(a,b) in enumerate(zip(cr, dr)))
    save("score", "reading group pages paragraphs edges sum S E R lower_eq ties p", summary)
    save("intervals", "reading clear low high contrast contrast_low contrast_high call", intervals)
    save("draws", "reading group draw sum", draws)
    save("bootstrap", "reading draw clear drawing contrast", boots)
    for stem in ("score", "intervals"):
        print((OUT / (stem+".csv")).read_text(), end="")
    print({("persistent",)*2:"supported", ("confined",)*2:"refuted"}.get(tuple(calls), "undecided"))


if __name__ == "__main__":
    score(Path(sys.argv[1]), Path(sys.argv[4]))
