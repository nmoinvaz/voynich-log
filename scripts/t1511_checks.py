#!/usr/bin/env python3
"""Compare t1511_recount.py output with the T639 report and F716.

Usage: python3 -I -B t1511_checks.py RECOUNT_TXT CHECKS_CSV
"""
import csv
import math
import sys
from itertools import permutations, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1511_recount as R

# results/t639/tables.md: expected, target, then (completed, R1, R2, both) per control
T639 = {
    ("ZL3b", "A"): ("14.228", 28, (20, 6, 3, 2), (20, 0, 0, 0)),
    ("ZL3b", "B"): ("10.890", 22, (20, 7, 1, 1), (20, 0, 0, 0)),
    ("IT2a", "A"): ("13.531", 27, (20, 5, 2, 1), (20, 0, 1, 0)),
    ("IT2a", "B"): ("10.517", 21, (20, 6, 3, 0), (20, 0, 0, 0)),
}
# results/t636/tables.md, directed pairs: within-paragraph q above ch and page expectation
T636 = {("ZL3b", "A"): (32, "14.228"), ("ZL3b", "B"): (31, "10.890"),
        ("IT2a", "A"): (31, "13.531"), ("IT2a", "B"): (31, "10.517")}
NAMES = ("completed", "R1", "R2", "both")


def tolerance(a, b, n=20):
    """4 SE of the difference of two counts out of n, plus half a unit."""
    if a in (0, n) or b in (0, n):
        pooled = (a + b + 1) / (2 * n + 2)
        variance = 2 * n * pooled * (1 - pooled)
    else:
        variance = a * (1 - a / n) + b * (1 - b / n)
    return 4 * math.sqrt(variance) + 0.5


def toy():
    paragraphs = [[("p", "ch" if g == "c" else g) for g in word] for word in ("oyqtcd", "qctqo")]
    s = R.Section(paragraphs)
    total, count = [0.0] * 4, 0
    for choice in product(*(permutations(m) for m in s.pools.values())):
        order = list(range(s.n))
        for members, drawn in zip(s.pools.values(), choice):
            for a, b in zip(members, drawn):
                order[a] = b
        text = [s.text[i] for i in order]
        total[0] += s.forward(text)
        total[1] += sum(text[i] == "ch" and text[j] == "q" for i, j in s.adjacent)
        for k, d in ((2, 1), (3, 2)):
            total[k] += sum(w for i, j, w in s.lagpairs[d] if text[i] == "q" and text[j] == "ch")
        count += 1
    exact = [t / count for t in total]
    assert all(abs(a - b) < 1e-12 for a, b in zip(exact, s.expectations(s.text))), exact
    return count


def main(source, target_path):
    mine = {}
    for line in open(source).read().splitlines()[1:]:
        f = line.split()
        cell = mine.setdefault((f[0], f[1]), {"observed": int(f[4]), "expected": f[5], "target": int(f[6])})
        cell[f[7]] = tuple(map(int, f[8:12]))
    rows = []

    def row(name, theirs, ours, tol, deciding, ok):
        rows.append((name, theirs, ours, tol, "yes" if deciding else "no", "yes" if ok else "no"))

    def exact(name, theirs, ours, deciding=True):
        row(name, theirs, ours, "exact", deciding, theirs == ours)

    def drawn(name, theirs, ours, deciding=True):
        tol = tolerance(theirs, ours)
        row(name, theirs, ours, f"{tol:.2f}", deciding, abs(theirs - ours) <= tol)

    gates = []
    for key, (expected, target, *controls) in T639.items():
        cell, label = mine[key], " ".join(key)
        exact(f"{label} expected q above ch", expected, cell["expected"])
        exact(f"{label} target", target, cell["target"])
        exact(f"{label} observed q above ch (T636)", T636[key][0], cell["observed"], False)
        exact(f"{label} expected q above ch (T636)", T636[key][1], cell["expected"], False)
        for kind, theirs in zip(("ordered", "cluster"), controls):
            for name, a, b in zip(NAMES, theirs, cell[kind]):
                drawn(f"{label} {kind} {name}", a, b)
            passes = [v[3] >= 18 if kind == "ordered" else v[0] == 20 and v[3] <= 1
                      for v in (theirs, cell[kind])]
            words = ["pass" if p else "fail" for p in passes]
            row(f"{label} {kind} gate", *words, "same, or count within tolerance", True,
                passes[0] == passes[1] or abs(theirs[3] - cell[kind][3]) <= tolerance(theirs[3], cell[kind][3]))
            gates.append(passes)

    expected = [float(c["expected"]) for c in mine.values()]
    targets = [c["target"] for c in mine.values()]
    exact("F716 expected low", "10.5", f"{min(expected):.1f}")
    exact("F716 expected high", "14.2", f"{max(expected):.1f}")
    exact("F716 target low", 21, min(targets))
    exact("F716 target high", 28, max(targets))
    for name, k, low, high in (("R1", 1, 5, 7), ("R2", 2, 1, 3), ("both", 3, 0, 2)):
        ours = [c["ordered"][k] for c in mine.values()]
        drawn(f"F716 ordered {name} low", low, min(ours))
        drawn(f"F716 ordered {name} high", high, max(ours))
    exact("F716 bar", 18, 18)
    for key, cell in mine.items():
        drawn(f"F716 {' '.join(key)} cluster called ordered", 0, cell["cluster"][3])
    calls = ["control-failed" if not all(g[i] for g in gates) else "scored" for i in (0, 1)]
    exact("outcome", *calls)
    exact("manuscript contrasts", "withheld", "withheld" if calls[1] == "control-failed" else "scored")
    orders = toy()
    exact(f"toy page matches all {orders} restricted orders", "yes", "yes", False)

    with open(target_path, "w", newline="") as handle:
        out = csv.writer(handle, lineterminator="\n")
        out.writerow(("name", "T639", "recount", "tolerance", "deciding", "pass"))
        out.writerows(rows)
    for flag in ("yes", "no"):
        picked = [r for r in rows if r[4] == flag]
        print(f"deciding={flag}: {sum(r[5] == 'yes' for r in picked)}/{len(picked)} pass")
    for r in rows:
        if r[5] == "no":
            print("FAIL", r)


if __name__ == "__main__":
    main(*sys.argv[1:3])
