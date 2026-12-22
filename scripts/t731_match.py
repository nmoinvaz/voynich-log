"""Compare marked and unmarked paragraph ends on the same pages."""
import argparse
from collections import defaultdict
from contextlib import redirect_stdout
from dataclasses import dataclass
from io import StringIO
from math import isclose
from pathlib import Path
from random import Random
from statistics import fmean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t727_joins as prev
from t727_joins import ROOT, check, row, table

OUT = ROOT / "t731"
GROUPS = ("All", "Adjacent", "Elsewhere")


@dataclass(frozen=True)
class Line:
    key: tuple
    count: int
    value: float
    group: str

    @property
    def page(self):
        return self.key[0]


def adjacent(seps):
    return len(seps) > 1 and seps[-1] == ","


def match(marked, controls):
    pages = defaultdict(lambda: defaultdict(list))
    for other in controls:
        pages[other.page][other.count].append(other)
    pairs = []
    for line in marked:
        pool = pages[line.page]
        if pool:
            distance = min(abs(line.count-n) for n in pool)
            donors = [r for n, values in pool.items() if abs(line.count-n) == distance for r in values]
            pairs.append((line, distance, donors))
    return pairs


def estimate(pairs):
    if not pairs:
        return None
    groups = defaultdict(list)
    for line, distance, donors in pairs:
        control = fmean(other.value for other in donors)
        groups[line.page].append((line.value, control, line.value-control))
    n = len(groups)
    totals = np.array([np.sum(v, axis=0) for v in groups.values()])
    counts = np.array([len(v) for v in groups.values()])
    rng = Random(731)
    take = np.array([rng.choices(range(n), k=n) for _ in range(2000)])
    means = totals[take, 2].sum(axis=1)/counts[take].sum(axis=1)
    a, b, delta = totals.sum(axis=0)/counts.sum()
    check(isclose(a-b, delta, abs_tol=1e-12), "subtraction")
    return a, b, delta, *np.percentile(means, [2.5, 97.5])


def call(overall, near, other):
    if overall is None:
        return "untestable"
    if overall[-2] <= 0 <= overall[-1]:
        return "line-length artifact"
    if near is not None and other is not None and near[-2] > 0 and other[-2] <= 0 <= other[-1]:
        return "target-linked"
    return "mixed"


def fixture(fault):
    prev.fixture(None)
    check(adjacent(("", ".", "." if fault == "comma" else ",")) and
          not adjacent(("", ",", ".")) and not adjacent((",",)), "last gap")
    marked = [Line(("p", 1), 5, 6, "Adjacent"), Line(("p", 2), 6, 7, "Elsewhere"),
              Line(("q", 1), 5, 1, "Adjacent"), Line(("r", 1), 5, 2, "Adjacent")]
    a, b, c, d = [Line((p, j), n, v, "Plain") for j, (p, n, v) in
                  enumerate([("p", 5, 2), ("p", 5, 4), ("p", 7, 6), ("q", 5, 1)], 4)]
    pairs = match(marked, [a, b, c, d])
    if fault == "tie":
        pairs[1][2].pop()
    check(pairs == [(marked[0], 0, [a, b]), (marked[1], 1, [a, b, c]), (marked[2], 0, [d])],
          "ties and page selection")
    check(np.allclose(estimate(pairs), [14/3, 8/3, 2, 0, 3]), "page weighting")
    check(estimate(pairs[:2])[-3:] == (3, 3, 3) and estimate(pairs[-1:])[-3:] == (0, 0, 0), "plant")
    positive, zero, negative = (.1, .2), (-.2, -.1 if fault == "edge" else 0), (-.3, -.1)
    check([call(*case) for case in [(zero, positive, zero), (positive, positive, zero),
                                     (negative, None, zero), (None, None, None)]]
          == ["line-length artifact", "target-linked", "mixed", "untestable"], "decision precedence")


def control(repo, dl, fault):
    prev.reproduce(repo, dl, None)
    data = prev.inventory(repo, dl)
    with redirect_stdout(StringIO()) as log:
        prev.report(*data)
    check(log.getvalue().encode() == (ROOT / "t727/tables.md").read_bytes()+(
          b"!" if fault == "prior" else b""), "T727 mismatch")
    print("# T731 · Controls")
    print("\nT723 and T727 tables reproduced. T667 samples and original intervals matched.")
    table("Synthetic contrasts", "Sample Expected Recovered")
    for label, target in [("Shift", 3), ("Equal", 0)]:
        a = Line(("p", 1), 7, 2+target, "Adjacent")
        b = Line(("p", 2), 7, 2, "Plain")
        result = estimate(match([a], [b]))
        check(result[-3:] == (target,)*3, "constant shift")
        row(label, target, f"{result[2]:g}")
    return data


def verify(marked, controls, pairs):
    chosen = {x.key: (dist, {d.key for d in pool}) for x, dist, pool in pairs}
    check(len(chosen) == len(pairs), "duplicate marked lines")
    for line in marked:
        options = sorted((abs(d.count-line.count), d.key) for d in controls if d.page == line.page)
        if not options:
            check(line.key not in chosen, "cross-page match")
            continue
        n = options[0][0]
        check(chosen[line.key] == (n, {k for distance, k in options if distance == n}), "nearest donors")


def report(repo, dl, cells, labels, common, uncertain):
    by_reader = {}
    for name in prev.lines.READINGS:
        path = dl / "ivtff/GC2a-n.txt" if name == "GC2a" else repo / f"voynich_20261028/data/{name}-n.txt"
        _, loci = prev.iv.read(path)
        by_reader[name] = {(r["page"], r["num"]) for r in loci
                           if r["ltype"].startswith("P") and adjacent(r["seps"])}
    inward = set.union(*by_reader.values())
    check(inward <= uncertain, "adjacent locus unmarked")
    inventory, scores, decisions = [], [], []
    print("# T731 · Paragraph ends in the T723 complement")
    print("\nT727 reproduced. Counts refer to lines except where indicated.")
    for text in ("ZL3b-B", "GC2a-B", "ZL3b-A", "GC2a-A"):
        reader = text.split("-")[0]
        marked, controls = [], []
        for k, words, _, value in cells[text, "Final"][2]:
            if labels.get(k) == "Clean":
                continue
            check(k in common, "missing reader")
            kind = "Adjacent" if k in inward else "Elsewhere" if k in uncertain else "Plain"
            line = Line(k, sum(map(bool, words)), value, kind)
            (controls if kind == "Plain" else marked).append(line)
        pairs = match(marked, controls)
        verify(marked, controls, pairs)
        estimates = {}
        for group in GROUPS:
            targets = [x for x in marked if group == "All" or x.group == group]
            all_pairs = [p for p in pairs if group == "All" or p[0].group == group]
            exact = [p for p in all_pairs if p[1] == 0]
            donors = {d.key for _, _, pool in all_pairs for d in pool}
            distances = [d for _, d, _ in all_pairs]
            own = sum(x.key in by_reader[reader] for x in targets)
            inventory.append((text, group, len(targets), own, len(exact), len(all_pairs)-len(exact),
                              len(targets)-len(all_pairs), len(donors), len(controls)-len(donors),
                              sum(len(pool) > 1 for _, _, pool in all_pairs),
                              f"{fmean(distances):.3f}" if distances else "—", max(distances, default="—")))
            for mode, subset in (("Nearest", all_pairs), ("Exact", exact)):
                stats = estimate(subset)
                estimates[group, mode] = len(subset), stats
                values = prev.fmt(stats) if stats is not None else ["—"]*5
                scores.append((text, group, mode, len(subset), len({x.page for x, _, _ in subset}), *values))
        for mode in ("Nearest", "Exact"):
            total, *pieces = [estimates[g, mode] for g in GROUPS]
            check(total[0] == sum(n for n, s in pieces), "subgroup counts")
            if total[0]:
                check(isclose(total[0]*total[1][2], sum(n*s[2] for n, s in pieces if n), abs_tol=1e-10),
                      "subgroup reconstruction")
        decisions.append((text, "deciding" if text == "ZL3b-B" else "beside",
                          call(*(estimates[g, "Nearest"][1] for g in GROUPS))))
    for heading, fields, rows in [
        ("Matching inventory", "Group Marked Own-adjacent Exact Fallback Unmatched Donors Unused Ties Mean-distance Max-distance", inventory),
        ("Matched estimates", "Group Mode Lines Pages Marked-D Control-D Difference Low High", scores),
        ("Exploratory decision", "Role Result", decisions)
    ]:
        table(heading, "Reading "+fields)
        for item in rows:
            row(*item)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("fixture", "control", "score"))
    parser.add_argument("--mutate", choices=("tie", "edge", "comma", "prior"))
    args = parser.parse_args(sys.argv[5:])
    fixture(args.mutate)
    if args.mode != "fixture":
        repo, dl = Path(sys.argv[1]), Path(sys.argv[4])
        with redirect_stdout(StringIO()) as buffer:
            data = control(repo, dl, args.mutate)
        if args.mode == "control":
            print(buffer.getvalue(), end="")
        else:
            check(buffer.getvalue().encode() == (OUT / "control.md").read_bytes(), "control changed")
            report(repo, dl, *data)
