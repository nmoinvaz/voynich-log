"""Freeze paragraph groups and test fill statistics on synthetic orderings."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from itertools import permutations
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t841_gate as base
from t824_gate import require, table

ROOT = HERE.parent / "results"
OUT = ROOT / "t846"
GROUPS = ("clear", "drawing", "T", "S")


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def save(name, header, rows):
    data = table(header, rows)
    path = OUT / (name + ".csv")
    if "--verify" in sys.argv:
        require(path.read_bytes() == data, "replay " + name)
    else:
        path.write_bytes(data)


def rng(i, j, arm, trial, purpose):
    return np.random.default_rng([846, i, j, arm, trial, purpose])


def panels():
    tags = {}
    for r in read(ROOT / "t786/pages.csv"):
        if r["ref_L"] in ("A", "B"):
            tag = r["ref_L"], r["ref_I"]
            require(tags.setdefault(r["page"], tag) == tag, "panel conflict")
    require(Counter(t[1] for t in tags.values()) ==
            {"H":127, "B":19, "P":16, "C":4, "T":6, "S":25}, "panel map")
    return tags


def classify(kind, texts):
    marked = any("<->" in text or "<~>" in text for text in texts)
    if kind in ("T", "S") and not marked:
        return "clear", 0
    if kind in ("H", "B", "P", "C") and marked:
        return "drawing", 1
    return "excluded", int(marked)


def membership(repo, dl, name, tags, ordered=False):
    path = repo / "voynich_20261028/data" / (name + "-n.txt")
    raw = path.read_text().splitlines()
    layout = base.marks.Layout(base.marks.parse(raw), "explicit")
    text = {(m[1], int(m[2])): m[4] for line in raw if (m := base.marks.P.match(line))}
    parts, _, digest = base.sample(repo, dl, name, ordered)
    anchor = next(r for r in read(ROOT / "t841/gate.csv") if r["reading"] == name)
    require(digest == anchor["sha256"], "source changed")
    frozen = [(r["section"], r["page"], int(r["first"]), int(r["last"]),
               list(map(int, r["sorted_interiors"].split())))
              for r in read(ROOT / "t841/inventory.csv") if r["reading"] == name]
    require([(s, p, a, b, sorted(v)) for s, p, a, b, v in parts] == frozen, "T841 inventory")
    groups = defaultdict(list)
    rows = []
    for part in parts:
        s, page, first, last, v = part
        keys = layout.piece[page, first]
        require(len(keys) == len(v)+2 and keys[-1] == (page, last), "paragraph bounds")
        language, kind = tags[page]
        require(s == language, "language")
        group, mark = classify(kind, [text[k] for k in keys])
        rows.append([name, page, first, last, s, kind, mark, group, len(v)])
        groups[group].append(part)
        if group == "clear":
            groups[kind].append(part)
    return groups, rows


def resample(parts, random):
    # Sum absolute differences, their expectation and pair counts by page.
    by_page = defaultdict(lambda: [0, 0., 0])
    for _, page, _, _, v in parts:
        row = by_page[page]
        row[0] += int(base.total(v))
        row[1] += float(base.contribution(v))
        row[2] += len(v) - 1
    values = np.array([by_page[k] for k in sorted(by_page)])
    n = len(values)
    draws = random.integers(n, size=(2000, n))
    observed, expected, counts = values[draws].sum(axis=1).T
    require(np.all(expected > 0), "zero E in page draw")
    return 1 - (observed/counts)/(expected/counts)


def detected(p, reduction):
    return p <= .05 and reduction >= Fraction(1, 10)


def fixture():
    require(classify("T", ["x", "y"]) == ("clear", 0) and
            classify("S", ["<->x", "y"]) == ("excluded", 1) and
            classify("H", ["x", "y<~>"]) == ("drawing", 1) and
            classify("P", ["x", "y"]) == ("excluded", 0), "group fixture")
    parts = [("A", "f1r", 1, 6, [1, 1, 3, 3]), ("A", "f2r", 1, 6, [2, 2, 6, 6])]
    alt = [(s, p, a, b, [v[0], v[2], v[1], v[3]]) for s, p, a, b, v in parts]
    sums = []
    for v in permutations(parts[0][-1]):
        require(base.total(v) == base.total(v[::-1]), "reversal")
        sums.append(int(base.total(v)))
    require(Fraction(sum(sums), len(sums)) == base.contribution(parts[0][-1]), "toy mean")
    require(base.observed(parts) == 6 and base.edges(parts) == 6, "bridge")
    a = resample(parts, rng(2, 0, 0, 0, 2))
    b = resample(parts, rng(2, 1, 0, 0, 2))
    c = resample(alt, rng(2, 2, 0, 0, 2))
    if "--mutate=page" in sys.argv:
        c[0] = a[0]
    require(np.allclose(a, .5) and np.allclose(b-a, 0) and np.allclose(a-c, 1),
            "page bootstrap contrast")
    require(detected(.05, .10) and not detected(.051, .10) and not detected(.05, .099),
            "threshold")
    save("toy", "permutations expected_sum edges equal_contrast known_contrast",
         [[len(sums), sum(sums)//len(sums), base.edges(parts), (b-a).mean(), (a-c).mean()]])


def gate(repo, dl):
    fixture()
    tags = panels()
    save("panels", "page language type", [[p, *t] for p, t in sorted(tags.items())])
    inventory, trials, summary = [], [], []
    for i, name in enumerate(base.NAMES):
        groups, rows = membership(repo, dl, name, tags)
        inventory.extend(rows)
        for j, label in enumerate(GROUPS[:2]):
            parts = groups[label]
            require(parts and all(v == sorted(v) for *_, v in parts), "unordered gate")
            expected = base.expectation(parts) * base.edges(parts)
            require(expected > 0, "no variation")
            calls = [0, 0]
            for arm, rho in enumerate((0, .35)):
                for t in range(1, 101):
                    fake = base.synthetic(parts, rho, rng(i, j, arm, t, 0))
                    value = base.observed(fake)
                    null = base.exchanges(parts, 999, rng(i, j, arm, t, 1))["pooled"]
                    p = base.lower(null, value)
                    reduction = 1 - value / expected
                    hit = detected(p, reduction)
                    calls[arm] += int(hit)
                    trials.append([name, label, rho, t, value, f"{float(reduction):.8f}",
                                   f"{p:.3f}", int(hit)])
            status = "pass" if calls[0] <= 10 and calls[1] >= 80 else "untestable"
            summary.append([name, label, len({p[1] for p in parts}), len(parts),
                            base.edges(parts), *calls, status])
            print(summary[-1], flush=True)
    save("inventory", "reading page first last section type marked group interiors", inventory)
    save("trials", "reading group rho trial sum R p called", trials)
    audit = []
    for name, group, *rest in summary:
        plants = [r for r in trials if r[:3] == [name, group, .35]]
        audit.append([name, group, sum(float(r[6]) <= .05 for r in plants),
                      sum(float(r[5]) >= .10 for r in plants),
                      f"{sum(float(r[5]) for r in plants)/len(plants):.6f}"])
    save("diagnosis", "reading group p_only R_only mean_planted_R", audit)
    counts = []
    for name in base.NAMES:
        for group in (*GROUPS, "excluded"):
            sub = [r for r in inventory if r[0] == name and
                   (r[7] == group or (r[7] == "clear" and r[5] == group))]
            counts.append([name, group, len({r[1] for r in sub}), len(sub), sum(r[8]-1 for r in sub)])
    save("samples", "reading group pages paragraphs pairs", counts)
    save("gate", "reading group pages paragraphs edges negatives plants status", summary)
    require(all(r[-1] == "pass" for r in summary), "untestable")


if __name__ == "__main__":
    gate(Path(sys.argv[1]), Path(sys.argv[4]))
