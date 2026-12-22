"""Refit the first interior third with and without the second word."""
import argparse
from contextlib import redirect_stdout
from io import StringIO
from math import isclose
from pathlib import Path
from statistics import fmean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t688_slope as prior
from t688_slope import old, row, table

page_ci = old.old.page_ci


def matched(sample, mutation=""):
    return [(p, w) for p, w in sample if len(w[2:-1]) >= (3 if mutation == "minimum" else 4)]


def local(sample, sd, omit=False, mutation=""):
    start = 2 if omit and mutation != "retain" else 1
    return [old.slope(w[start:-1], sd, "first") for _, w in sample]


def difference(w, mutation=""):
    return w[1] - fmean(w[2:-1] if mutation == "mean" else w[1:-1])


def decision(pairs):
    if all(before[1] > 0 and after[1] <= 0 <= after[2] for before, after in pairs):
        return "word 2"
    if any(before[1] > 0 and after[1] > 0 for before, after in pairs):
        return "persists"
    return "unclear"


def fixtures(mutation):
    prior.fixtures(None)
    dip = ("a", [8, 1, 3, 3, 3, 3, 7])
    rise = ("b", [8, 1, 2, 3, 4, 5, 7])
    sample = matched([dip, rise, ("c", [2]*6)], mutation)
    if sample != [dip, rise]:
        raise ValueError("line minimum failed")
    if local(sample, 2) != [4., 2.] or local(sample, 2, True, mutation) != [0., 1.5]:
        raise ValueError("first-third removal failed")
    if not isclose(difference(dip[1], mutation), -1.6):
        raise ValueError("interior mean failed")
    pos, zero, neg = (2, 1, 3), (1, .01 if mutation == "touch" else 0, 2), (-2, -3, -1)
    if (decision([(pos, zero)]*2) != "word 2"
            or decision([(pos, zero), (pos, pos)]) != "persists"
            or decision([(pos, zero), (pos, neg)]) != "unclear"):
        raise ValueError("decision boundary failed")


def fmt(values):
    return [f"{v:+.6f}" for v in values]


def reproduce(repo, dl, mutation):
    gate = StringIO()
    with redirect_stdout(gate):
        ready, plants, passed = prior.screen(repo, dl, mutation)
    if not passed or not (prior.ROOT / "plan.md").read_text().endswith(gate.getvalue()):
        raise ValueError("frozen list failed")
    if set(ready) != prior.EXPECTED | prior.BESIDE | prior.DECIDING:
        raise ValueError("sample changed")
    report = StringIO()
    with redirect_stdout(report):
        print("# T688 · Interior length slopes")
        table("Planted slopes", "Text Trials Minimum Maximum Highest-upper Passes")
        for record in plants:
            row(*record)
        old.measure(ready)
    expected = (prior.ROOT / "tables.md").read_bytes()
    if mutation == "tables":
        expected = expected[:-1]
    if report.getvalue().encode() != expected:
        raise ValueError("T688 reproduction failed")
    lines = expected.decode().split("## Interior thirds")[1].splitlines()
    base = {}
    for key, (sample, sd, _) in ready.items():
        result = page_ci([p for p, _ in sample], local(sample, sd))
        if mutation == "baseline":
            result = [v+.01 for v in result]
        prefix = "| " + " | ".join([key, *fmt(result)]) + " |"
        if not any(line.startswith(prefix) for line in lines):
            raise ValueError("first-third baseline failed")
        base[key] = result
    return ready, base


def report(ready, base):
    print("# T697 · Exploratory first-third comparison")
    print("\nThe T688 gate and complete tables reproduced exactly. "
          "Every original first-third slope and interval matched at printed precision.")
    table("Original baseline and sample losses", "Text Original Lost Kept Pages Mean Low High")
    pairs = {}
    for key, (sample, sd, _) in ready.items():
        keep = matched(sample)
        pages = [p for p, _ in keep]
        row(key, len(sample), len(sample)-len(keep), len(keep), len(set(pages)), *fmt(base[key]))
        before, after = local(keep, sd), local(keep, sd, True)
        pairs[key] = (page_ci(pages, before), page_ci(pages, after),
                      page_ci(pages, [y-x for x, y in zip(before, after, strict=True)]))
    table("Matched slopes", "Text With Low High Without Low High Change Low High")
    for key, estimates in pairs.items():
        row(key, *(v for group in estimates for v in fmt(group)))
    zl = sorted(prior.DECIDING)
    outcome = decision([pairs[k][:2] for k in zl])
    original = decision([(base[k], pairs[k][1]) for k in zl])
    print(f"\nExploratory rule on matched ZL lines — {outcome}.")
    print(f"\nUsing original baselines — {original}.")
    for label, restrict in (("Original", False), ("Matched", True)):
        table(label + " word 2 minus interior mean", "Text Lines Raw Low High Standardized Low High")
        for key, (sample, sd, _) in ready.items():
            keep = matched(sample) if restrict else sample
            raw = page_ci([p for p, _ in keep], [difference(w) for _, w in keep])
            row(key, len(keep), *fmt(raw), *fmt(v/sd for v in raw))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mutate", choices=("minimum", "retain", "mean", "touch", "tables", "baseline"))
    args = parser.parse_args(sys.argv[5:])
    fixtures(args.mutate)
    ready, base = reproduce(Path(sys.argv[1]), Path(sys.argv[4]), args.mutate)
    report(ready, base)
