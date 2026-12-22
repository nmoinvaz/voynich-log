"""Measure the order of the frozen interior totals."""
import csv
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t841_gate as g


def read(stem):
    with (g.OUT / (stem + ".csv")).open() as f:
        return list(csv.DictReader(f))


def score(repo, dl):
    status = read("gate")
    g.require([(r["reading"], r["status"]) for r in status] ==
              [(name, "pass") for name in g.NAMES], "gates")
    frozen = read("inventory")
    rows, details, draws, calls = [], [], [], []
    for index, name in enumerate(g.NAMES):
        parts, _, sha = g.sample(repo, dl, name, ordered=True)
        g.require(status[index]["sha256"] == sha, "source changed")
        expected = [(r["section"], r["page"], int(r["first"]), int(r["last"]),
                     list(map(int, r["sorted_interiors"].split())))
                    for r in frozen if r["reading"] == name]
        g.require([(s, pg, i, j, sorted(v)) for s, pg, i, j, v in parts] == expected,
                  "frozen sample mismatch")
        null = g.exchanges(parts, 9999, g.rng(index, 2, 0, 1))
        draws.extend([name, i+1, a, b, a+b] for i, (a, b) in enumerate(zip(null["A"], null["B"])))
        for s, page, first, last, v in parts:
            details.append([name, s, page, first, last, " ".join(map(str, v)),
                            int(g.total(v)), str(g.contribution(v))])
        for scope in ("pooled", "A", "B"):
            subset = [row for row in parts if scope in ("pooled", row[0])]
            value = g.observed(subset)
            n = g.edges(subset)
            mean = g.expectation(subset)
            p = g.lower(null[scope], value)
            rows.append([name, scope, len(subset), n, value, f"{value/n:.6f}",
                         f"{float(mean):.6f}", f"{null[scope].mean()/n:.6f}",
                         f"{100*(1-value/n/float(mean)):.4f}",
                         int(np.sum(null[scope] <= value)), int(np.sum(null[scope] == value)),
                         f"{p:.4f}"])
            if scope == "pooled":
                calls.append(p <= .05)
    g.save("paragraphs", "reading section page first last interiors sum expected_sum", details)
    g.save("draws", "reading draw A B pooled", draws)
    g.save("score", "reading scope paragraphs edges sum S exact_mean draw_mean reduction_pct lower_eq ties p", rows)
    print((g.OUT / "score.csv").read_text(), end="")
    print(("refuted", "undecided", "supported")[sum(calls)])


if __name__ == "__main__":
    score(Path(sys.argv[1]), Path(sys.argv[4]))
