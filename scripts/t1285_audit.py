"""Arithmetic checks from the printed T739 tables alone."""
import csv
from math import fsum
from pathlib import Path
import re
import sys

REPORT = Path(__file__).resolve().parents[1] / "results/t739/t739.md"
LINES = REPORT.read_text().splitlines()
DESIGNS = ("fixed", "binomial", "midp")


def fields(line):
    return LINES[line-1].strip("| ").split(" | ")


def numbers(text):
    return [int(x) for x in re.findall(r"\d+", text)]


def criteria(hits, expectations, maximum):
    steps = [b-a for a, b in zip(hits, hits[1:])]
    crossing = next((e for i, e in enumerate(expectations) if min(hits[i:]) >= 160), None)
    drop = max(0, -min(steps)) / 2
    rise = max(0, max(steps)) / 2
    return drop, rise, crossing, maximum <= .055 and drop <= 10 and rise <= 30


def audit(out):
    counts = [[] for _ in DESIGNS]
    expectations = []
    with out.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["report_line", "quantity", "printed", "derived", "agreement"])

        def compare(row, key, printed, value):
            writer.writerow([row, key, printed, value, printed == value])

        for line in range(17, 33):
            name, n, e, sd, cut, goal, *rates = fields(line)
            mean, fixed, binomial, scaled = fields(line+21)
            compare(line+21, "E", mean, e)
            x = float(e)
            expectations.append(x)
            lo, hi = (x-.005)*1.37, (x+.005)*1.37
            compare(line, "rounding compatible", True,
                    max(lo, float(scaled)-.005, int(goal)-.5)
                    <= min(hi, float(scaled)+.005, int(goal)+.5))
            compare(line, "shared false positives", rates[3], rates[4])
            for i, design in enumerate(DESIGNS):
                k, pct = numbers(rates[i])
                counts[i].append(k)
                compare(line, design+" percent", pct, round(k/2))
            # This is the goal alone. It ignores both swaps and the starting total.
            p = 1.37*x/int(n)
            mass = [(1-p)**int(n)]
            for k in range(int(n)):
                mass.append(mass[-1]*(int(n)-k)/(k+1)*p/(1-p))
            tail = fsum(mass[int(cut):])
            writer.writerow([line, "goal tail using printed E", "", f"{tail:.8f}", "diagnostic"])

        passing = []
        for i, hits in enumerate(counts):
            name, maximum, drop, rise, crossing, passes = fields(9+i)
            d, r, c, ok = criteria(hits, expectations, float(maximum))
            compare(9+i, "drop", drop, str(d))
            compare(9+i, "rise", rise, str(r))
            compare(9+i, "persistent crossing", crossing, f"{c:.1f}")
            compare(9+i, "passes", passes, "yes" if ok else "no")
            if ok:
                passing.append((c, name))
        compare(3, "recommendation", LINES[2].split("**")[1], min(passing)[1])
        for line in range(65, 83):
            name, n, e, old, count, gate, rate = fields(line)
            k, pct = numbers(count)
            compare(line, "post hoc percent", pct, round(k/2))
            compare(line, "post hoc gate", gate, "testable" if k >= 160 else "untestable")


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
