"""Choose a rank correlation from the archived sorted length multisets only."""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t846_gate as prior
from t846_gate import ROOT, base, read, require, table

OUT = ROOT / "t849"
NAMES = sorted(base.NAMES)
GROUPS = sorted(prior.GROUPS)
PRIMARY = ("clear", "drawing")


def save(name, header, rows):
    data = table(header, rows)
    path = OUT / (name + ".csv")
    if "--verify" in sys.argv:
        require(path.read_bytes() == data, "replay " + name)
    else:
        path.write_bytes(data)


def rng(name, group, arm, trial, purpose):
    return np.random.default_rng([849, NAMES.index(name), GROUPS.index(group), arm, trial, purpose])


def key(row):
    return row["reading"], row["page"], int(row["first"]), int(row["last"])


def frozen():
    groups = defaultdict(list)
    anchor = read(ROOT / "t841/inventory.csv")
    rows = read(ROOT / "t846/inventory.csv")
    require(len(anchor) == len(rows), "inventory size")
    panels = {r["page"]:(r["language"], r["type"]) for r in read(ROOT / "t846/panels.csv")}
    for a, r in zip(anchor, rows):
        name, p, first, last = key(r)
        require(key(a) == key(r) and a["section"] == r["section"], "inventory key")
        require(panels[p] == (r["section"], r["type"]), "panel assignment")
        v = list(map(int, a["sorted_interiors"].split()))
        require(sorted(v) == v and len(v) == int(r["interiors"]), "sorted totals")
        part = (r["section"], p, first, last, v)
        groups[name, r["group"]].append(part)
        if r["group"] == "clear":
            groups[name, r["type"]].append(part)
    for r in read(ROOT / "t846/samples.csv"):
        parts = groups[r["reading"], r["group"]]
        require(len(parts) == int(r["paragraphs"]) and base.edges(parts) == int(r["pairs"]),
                "frozen group sizes")
    return groups


def planted(parts, innovations, rho):
    # Each column block restarts with its own standard normal.
    sums = np.zeros(len(innovations), dtype=np.int64)
    offset = 0
    scale = np.sqrt(1-rho*rho)
    for *_, v in parts:
        scores = innovations[:,offset:offset+len(v)].copy()
        offset += len(v)
        for i in range(1, len(v)):
            scores[:,i] = rho*scores[:,i-1] + scale*scores[:,i]
        ranks = np.argsort(np.argsort(scores, axis=1), axis=1)
        sums += base.total(np.array(v)[ranks])
    require(offset == innovations.shape[1], "normal matrix")
    return sums


def fixture():
    example = [("A", "test", 1, 6, [2, 2, 5, 10]), ("A", "test", 7, 12, [1, 3, 4, 8])]
    for rho in (0., .35, .67):
        random = np.random.default_rng(849)
        noise = random.standard_normal((10, 8))
        fast = planted(example, noise, rho)
        random = np.random.default_rng(849)
        direct = [base.observed(base.synthetic(example, rho, random)) for _ in noise]
        if "--mutate=rank" in sys.argv:
            direct[0] += 1
        require(direct == fast.tolist(), "T841 rank plants")


def calibrate():
    fixture()
    samples = frozen()
    grid, choices = [], []
    for name in NAMES:
        for group in PRIMARY:
            parts = samples[name, group]
            n = sum(len(p[-1]) for p in parts)
            noise = rng(name, group, 3, 0, 0).standard_normal((500, n))
            denom = 500 * base.expectation(parts) * base.edges(parts)
            previous = None
            for index in range(100):
                sums = planted(parts, noise, index/100)
                mean = 1 - int(sums.sum()) / denom
                grid.append([name, group, f"{index/100:.2f}", int(sums.sum()), f"{float(mean):.8f}"])
                if mean >= Fraction(1,5):
                    break
                previous = mean
            good = previous is not None and Fraction(1,5) <= mean <= Fraction(22,100)
            choices.append([name, group, f"{(index-1)/100:.2f}", f"{float(previous):.8f}"
                            if previous is not None else "", f"{index/100:.2f}",
                            f"{float(mean):.8f}", "pass" if good else "untestable"])
            print(choices[-1], flush=True)
    save("grid", "reading group rho sum_500 mean_R", grid)
    save("choices", "reading group previous_rho previous_R rho mean_R status", choices)
    require(all(r[-1] == "pass" for r in choices), "untestable")


if __name__ == "__main__":
    calibrate()
