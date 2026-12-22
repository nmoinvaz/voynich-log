"""T743: join the unit list with the binomial runs; write results/t743/t743.md (notes.md plus tables), calls.json and t743.svg.

Usage: python3 -s -B t743_report.py
"""
import csv
import json
from pathlib import Path

import data_graphs as G

RESULTS = Path(__file__).resolve().parents[1] / "results"
OUT = RESULTS / "t743"
TRIALS, KEPT = 200, 160
SIDES = (("excess", "logged excess"), ("null", "logged null"), ("not read", "count withheld"))
KINDS = {"excess": "stands (excess)", "null": "WEAK (null)", "not read": "weak (not read)"}


def load():
    units = json.loads((OUT / "units.json").read_text())
    runs = {}
    for path in sorted(OUT.glob("run_*.json")):
        runs.update(json.loads(path.read_text()))
    regate = {x["label"]: x for x in json.loads((RESULTS / "t739/regate.json").read_text())}
    for u in units:
        if u["task"] in ("t732", "t736"):
            label = f"T{u['task'][1:]} {u['reading']} {u['unit']}"
            x = regate[label]
            if abs(x["E"] - u["E"]) > 1e-9 or x["pairs"] != u["pairs"]:
                raise ValueError(f"{label}: regate unit differs from the logged one")
            u["run"] = dict(cut=x["cut"], detected=x["detect"]["binomial"], completed=x["completed"]["binomial"], predicted=None)
        else:
            u["run"] = runs[u["id"]]
        r = u["run"]
        u["kept"] = r["detected"] >= KEPT
        u["call"] = KINDS["excess"] if u["side"] == "excess" else f"stands ({u['side']})" if u["kept"] else KINDS[u["side"]]
    return units


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def write_tables(units):
    findings = sorted({u["finding"] for u in units}, key=lambda f: int(f[1:]))
    rows = []
    for f in findings:
        us = [u for u in units if u["finding"] == f]
        rows.append((f, len(us), sum(u["kept"] for u in us), sum(u["side"] == "excess" for u in us),
                     sum(u["side"] == "null" and u["kept"] for u in us), sum(u["side"] == "null" and not u["kept"] for u in us),
                     sum(u["side"] == "not read" and not u["kept"] for u in us),
                     sum(u["gate"] == "testable" and not u["kept"] for u in us)))
    with open(RESULTS.parent / "findings.csv", newline="") as f:
        verdicts = {r["id"]: r for r in csv.DictReader(f)}
    heads = []
    for f in findings:
        us = [u for u in units if u["finding"] == f]
        gated = [u for u in us if u["gate"] != "not gated"]
        heads.append((f, verdicts[f]["task_id"], verdicts[f]["verdict"], len(us), sum(u["gate"] == "testable" for u in gated),
                      len(gated) - sum(u["gate"] == "testable" for u in gated), len(us) - len(gated)))
    md = ["## Findings, verdicts and fixed-gate calls\n"]
    md += table(["Finding", "Task", "Verdict", "Units", "Fixed: testable", "Fixed: untestable", "Not gated"], heads)
    md += ["", "## Binomial calls by finding\n"]
    md += table(["Finding", "Units", "Binomial ≥80%", "Excess", "Null, kept", "Null, weak", "Not read, weak", "Testable by fixed, under 80% by binomial"], rows)
    md += ["", "## By unit\n", "Binomial and predicted are detections of a 1.37 plant; binomial is of 200 trials. Predicted is plant-free "
           "(T732 and T736 rows come from T739's code, which does not compute it).\n"]
    body = []
    for u in units:
        r = u["run"]
        fixed = "-" if u["detected"] is None else f"{u['detected']}/20"
        body.append((u["finding"], u["reading"], u["unit"].replace("|", " / "), f"{u['E']:.2f}", u["level"], u["gate"], fixed,
                     f"{r['detected']} ({100 * r['detected'] / TRIALS:g}%)", "-" if r["predicted"] is None else f"{r['predicted']:.0%}",
                     r["cut"], r["completed"], u["side"], u["call"]))
    md += table(["Finding", "Reading", "Unit", "E", "Level", "Fixed gate", "Fixed", "Binomial", "Predicted", "Cut", "Completed", "Side", "Call"], body)
    (OUT / "t743.md").write_text((OUT / "notes.md").read_text() + "\n" + "\n".join(md) + "\n")
    print("\n".join(md[:md.index("## By unit\n")]))
    (OUT / "calls.json").write_text(json.dumps([{k: v for k, v in u.items() if k != "O"} for u in units], indent=1) + "\n")


def sweep():
    points = []
    for path in sorted((RESULTS / "t739").glob("sweep_*.json")):
        points += json.loads(path.read_text())
    return sorted((p["E"], p["detect"]["binomial"] / TRIALS) for p in points)


def graph(units):
    W = 900
    box = (80, 120, 780, 360)
    svg = G.Svg(W)
    svg.text(16, 26, "Binomial detection of a 1.37 plant, unit by unit", size=16, fill=G.INK, weight="bold")
    svg.text(16, 47, "Every logged seven-pair unit. A null count below the 80% line cannot carry a 'no tie' call.")
    colors = {"excess": G.SERIES[0], "null": G.SERIES[1], "not read": G.SERIES[-1]}
    shapes = {"excess": "circle", "null": "diamond", "not read": "square"}
    G.legend(svg, W - 40, 100, [(label, colors[k]) for k, label in SIDES])
    x, y = G.axes(svg, *box, (1, 3000, "log"), (0, 1), "expected seven-pair count of the unit, E (log scale)",
                  "share of 200 plants detected", xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:.0%}")
    svg.line(box[0], y(.8), box[0] + box[2], y(.8), G.INK_SOFT, 1.5)
    svg.text(box[0] + 8, y(.8) - 7, "80%", size=11, fill=G.INK)
    curve = sweep()
    for (a, p), (b, q) in zip(curve, curve[1:]):
        svg.line(x(a), y(p), x(b), y(q), G.INK_SOFT, 1)
    svg.text(x(curve[0][0]) + 8, y(curve[0][1]) + 18, "line: T739's sweep at p < .05", size=11)
    G.better_hint(svg, *box, "inside", label="more power")
    series = [[(x(u["E"]), y(u["run"]["detected"] / TRIALS), u) for u in units if u["side"] == k] for k, _ in SIDES]
    for (kind, _), points in zip(SIDES, series):
        for px, py, u in points:
            G.marker(svg, shapes[kind], px, py, colors[kind],
                     f"{u['finding']} {u['reading']} {u['unit']}: E {u['E']:.1f}, {u['run']['detected']}/200, {u['side']}")
    find = lambda uid: next(u for u in units if u["id"] == uid)
    for uid, label, dx, dy in (("t737 ZL3b ring pairs", "rings (F825)", -120, -34), ("t705 ZL3b cross-break", "paragraph break (F788)", 34, 34),
                               ("t726 ZL3b label under line", "label under line (F821)", 30, 24)):
        u = find(uid)
        G.callout(svg, x(u["E"]), y(u["run"]["detected"] / TRIALS), f"{label} {100 * u['run']['detected'] / TRIALS:g}%", dx=dx, dy=dy)
    height = G.footnote(svg, ["t743_gate.py on T739's gate, 200 trials", "seed 743; T732 and T736 units on T739's seeds"], G.host_specs(), [],
                        box[1] + box[3] + 46, repo_url="https://github.com/nmoinvaz/voynich-log")
    (OUT / "t743.svg").write_text(svg.finish(height))


def main():
    units = load()
    write_tables(units)
    graph(units)


if __name__ == "__main__":
    main()
