"""Check calibrated plants on independent draws before scoring the groups."""
from fractions import Fraction
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t849_calibrate import OUT, PRIMARY, base, frozen, prior, read, require, rng, save


def gate():
    # Keep all synthetic fixture outputs in the new worktree.
    with patch.object(prior, "save", save):
        prior.fixture()
    groups = frozen()
    choices = read(OUT / "choices.csv")
    require([(r["reading"], r["group"], r["status"]) for r in choices] ==
            [(name, group, "pass") for name in sorted(base.NAMES) for group in PRIMARY],
            "calibration")
    trials, summary = [], []
    for row in choices:
        name, label = row["reading"], row["group"]
        parts = groups[name, label]
        expected = base.expectation(parts) * base.edges(parts)
        calls = [0, 0]
        for arm, rho in enumerate((0., float(row["rho"]))):
            for t in range(1, 101):
                fake = base.synthetic(parts, rho, rng(name, label, arm, t, 0))
                value = base.observed(fake)
                null = base.exchanges(parts, 999, rng(name, label, arm, t, 1))["pooled"]
                p = base.lower(null, value)
                reduction = 1 - value / expected
                hit = prior.detected(p, reduction)
                require(hit == (p <= .05 and reduction >= Fraction(1,10)), "joint test")
                calls[arm] += int(hit)
                trials.append([name, label, rho, t, value, f"{float(reduction):.8f}",
                               f"{p:.3f}", int(hit)])
        status = "pass" if calls[0] <= 10 and calls[1] >= 80 else "untestable"
        summary.append([name, label, row["rho"], len(parts), base.edges(parts), *calls, status])
        print(summary[-1], flush=True)
    save("trials", "reading group rho trial sum R p called", trials)
    save("gate", "reading group rho paragraphs edges negatives plants status", summary)
    require(all(r[-1] == "pass" for r in summary), "untestable")


if __name__ == "__main__":
    gate()
