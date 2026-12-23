"""T997: table and graph from the bench CSVs. Usage: t997_table.py results/t997"""
import csv
import statistics
import sys
from pathlib import Path

from data_graphs import (GRID, INK, INK_SOFT, SERIES, Svg, better_hint, callout, footnote,
                         host_specs, legend, marker, nice_log_ticks)

SCRIPTS = {
    "t920": ("t920_recount", "main run, 10,000 draws"),
    "t924": ("t924_recount", "one cell, ZL3b-B"),
    "t544": ("t544_unit_spaces", "verdict texts"),
    "t543": ("t543_own_model", "Italian texts"),
    "t535": ("t535_combined_edge", "full texts"),
    "t533": ("t533_edge_card", "verdict texts"),
    "t580": ("t580_soft_cap_run_on", "verdict texts"),
    "t524": ("t524_one_cipher", "texts and scores"),
}
LOAD_ERROR = "3.12 f-string syntax"
RESULT_DIFF = "set order, math.log2, float sum()"
out = Path(sys.argv[1])


def rows(name):
    return list(csv.DictReader((out / name).open()))


def measure(times, same, name):
    """Median seconds per interpreter, and whether every PyPy run matched CPython."""
    t = [r for r in times if r["name"] == name]
    if not t:
        return None
    ok = {i: all(r["exit"] == "0" for r in t if r["interpreter"] == i) for i in ("cpython", "pypy")}
    assert ok["cpython"], name
    s = [r for r in same if r["name"] == name]
    assert all(r["same"] == "yes" for r in s if r["interpreter"] == "cpython"), name
    seconds = {i: statistics.median(float(r["seconds"]) for r in t if r["interpreter"] == i)
               for i in ok}
    diff = sorted({Path(r["file"]).name for r in s if r["interpreter"] == "pypy" and r["same"] == "no"})
    return {"cpython": seconds["cpython"], "pypy": seconds["pypy"] if ok["pypy"] else None,
            "identical": ok["pypy"] and not diff, "diff": diff}


times, same = rows("times.csv"), rows("same.csv")
again = rows("rerun_times.csv"), rows("rerun_same.csv")
table = []
for key, (script, step) in SCRIPTS.items():
    for kind, name in (("unchanged", key), ("patched", key + "p")):
        m = measure(times, same, name)
        if m is None:
            continue
        r = measure(*again, name)
        assert (r["identical"], r["diff"]) == (m["identical"], m["diff"]), ("rerun differs", name)
        change = None if m["pypy"] is None else (m["pypy"] - m["cpython"]) / m["cpython"] * 100
        cause = "" if m["identical"] else LOAD_ERROR if m["pypy"] is None else RESULT_DIFF
        if cause == RESULT_DIFF:
            assert m["diff"] == ["result.json"], (name, m["diff"])
        table.append({"script": script, "kind": kind, "step": step, "cpython": m["cpython"],
                      "pypy": m["pypy"], "change": change, "identical": m["identical"],
                      "cause": cause})

with (out / "table.csv").open("w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["script", "kind", "step", "cpython_s", "pypy_s", "change_pct", "identical", "cause"])
    for r in table:
        w.writerow([r["script"], r["kind"], r["step"], f"{r['cpython']:.1f}",
                    "" if r["pypy"] is None else f"{r['pypy']:.1f}",
                    "" if r["change"] is None else f"{r['change']:+.1f}",
                    "yes" if r["identical"] else "no", r["cause"]])

for kind in ("unchanged", "patched"):
    print(f"\n{kind}\n\n| script | step | CPython s | PyPy s | change | identical | cause |")
    print("|---|---|---:|---:|---:|---|---|")
    for r in table:
        if r["kind"] == kind:
            pypy = "fails" if r["pypy"] is None else f"{r['pypy']:.1f}"
            change = "" if r["change"] is None else f"{r['change']:+.1f}%"
            print(f"| `{r['script']}` | {r['step']} | {r['cpython']:.1f} | {pypy} | {change} | "
                  f"{'yes' if r['identical'] else 'no'} | {r['cause']} |")
passed = sum(r["identical"] and r["change"] <= -50 for r in table if r["kind"] == "unchanged")
verdict = "supported" if passed >= 5 else "refuted" if passed < 3 else "undecided"
print(f"\n{passed} of {len(SCRIPTS)} byte-identical and at least 50% faster: {verdict}")

CPY, PYPY, PATCHED = SERIES[-1], SERIES[0], SERIES[1]
x, y, w, step = 172, 92, 500, 36
h = step * len(SCRIPTS)
lo, hi = 20, 600
svg = Svg(920)
svg.text(16, 24, "T997: one step of each script, CPython 3.14 against PyPy 3.11", size=14, fill=INK,
         weight="bold")
svg.text(16, 42, "Median wall time of three runs. Only the unchanged script counts toward the verdict.",
         size=11)
legend(svg, x + w, 66, [("CPython", CPY), ("PyPy, unchanged script", PYPY),
                        ("PyPy, quote-only copies", PATCHED)])


def xmap(v):
    from math import log10
    return x + (log10(v) - log10(lo)) / (log10(hi) - log10(lo)) * w


for v in nice_log_ticks(lo, hi):
    svg.line(xmap(v), y, xmap(v), y + h, GRID)
    svg.text(xmap(v), y + h + 15, f"{v:g}", size=11, anchor="middle", tabular=True)
svg.line(x, y + h, x + w, y + h, INK_SOFT)
svg.line(x, y, x, y + h, INK_SOFT)
svg.text(x + w / 2, y + h + 34, "wall time (seconds, log scale)", size=12, fill=INK, anchor="middle")
svg.text(x - 10, y - 10, "script", size=11, fill=INK, anchor="end")
svg.text(x + w + 100, y - 10, "unchanged", size=11, fill=INK, anchor="end")
svg.text(x + w + 190, y - 10, "copies", size=11, fill=INK, anchor="end")

for i, (key, (script, _)) in enumerate(SCRIPTS.items()):
    cy = y + step * i + step / 2
    svg.text(x - 10, cy + 4, script, size=11, fill=INK, anchor="end")
    mine = {r["kind"]: r for r in table if r["script"] == script}
    base = mine["unchanged"]
    points = [(base["cpython"], CPY, "CPython", cy)]
    for kind, color, label, dy in (("unchanged", PYPY, "PyPy", 0), ("patched", PATCHED, "PyPy copies", 7)):
        r = mine.get(kind)
        col = x + w + (100 if kind == "unchanged" else 190)
        if r is None:
            continue
        if r["pypy"] is None:
            svg.text(col, cy + 4, "fails to load", size=11, anchor="end")
            continue
        points.append((r["pypy"], color, label, cy + (dy if base["pypy"] is None else 0)))
        mark = "" if r["identical"] else " ≠"
        svg.text(col, cy + 4, f"{r['change']:+.1f}%{mark}", size=11, fill=INK, anchor="end",
                 tabular=True)
    svg.line(xmap(min(p[0] for p in points)), cy, xmap(max(p[0] for p in points)), cy, GRID, 3)
    for seconds, color, label, py in points:
        marker(svg, "circle", xmap(seconds), py, color, f"{script}, {label}: {seconds:.1f} s")
    if key == "t920":
        callout(svg, xmap(base["pypy"]), cy, "identical and over 50% faster", dx=30, dy=17)

better_hint(svg, x, y, w, h + 30, "below", label="faster", reverse=True)
svg.text(x + w + 190, y + h + 15, "≠ result.json differs", size=10, anchor="end")
height = footnote(svg, ["CPython 3.14.10", "PyPy 8.0.1 (Python 3.11.17)", "PYTHONHASHSEED=0, nice 10"],
                  host_specs(), ["shared machine, load average 9 to 18 during the runs"],
                  y + h + 56, "https://github.com/nmoinvaz/voynich-log")
(out / "times.svg").write_text(svg.finish(height))
