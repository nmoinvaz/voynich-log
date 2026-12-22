"""Accuracy against token split match for every T645 cell, both texts. Usage: t645_graph.py RESULTS_DIR (results/t645)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]); rows = [json.loads(ln) for name in ("control.jsonl", "main.jsonl") for ln in (out / name).read_text().splitlines()]
rows = list({(r["text"], r["share"], r["draw"], r["seed"]): r for r in rows}.values())
summ = json.loads((out / "summary.json").read_text())
TEXTS = [("t580", "T580 B seed 900", "circle", dg.SERIES[0]), ("t535", "T535 B seed 610", "diamond", dg.SERIES[1])]
X0, Y0, PW, PH, W = 80, 110, 760, 340, 1000
svg = dg.Svg(W)
dg.caption(svg, 60, 24, "The reading breaks between 91% and 84% of word tokens split right",
           "Final accuracy of one solve per cell against token split match. Cells start at the true split; 0, 25, 50, 75, 100% of mdl's wrong types take mdl's split.")
dg.legend(svg, W - 40, 80, [(label, color) for _, label, _, color in TEXTS])
X, Y = dg.axes(svg, X0, Y0, PW, PH, (.68, 1.0), (0, 1), "token split match (share of word tokens split as the cipher did)", "accuracy of one solve (share of letters)",
               xfmt=lambda v: f"{v:.2f}", yfmt=lambda v: f"{v:.1f}")
for ref, label in ((.60, "break at accuracy .60"),):
    svg.add(f'<line x1="{X0}" y1="{Y(ref):.1f}" x2="{X0 + PW}" y2="{Y(ref):.1f}" stroke="{dg.INK_SOFT}" stroke-width="1" stroke-dasharray="2 4"/>')
    svg.text(X0 + 6, Y(ref) - 5, label, size=10)
for sm, label in ((.85, "worth building at or below .85"), (.95, "not worth it above .95")):
    svg.add(f'<line x1="{X(sm):.1f}" y1="{Y0}" x2="{X(sm):.1f}" y2="{Y0 + PH}" stroke="{dg.INK_SOFT}" stroke-width="1" stroke-dasharray="2 4"/>')
    svg.text(X(sm) + (-5 if sm < .9 else 5), Y0 + 12, label, size=10, anchor="end" if sm < .9 else "start")
for t, label, shape, color in TEXTS:
    pts = summ["curves"][t]
    svg.add(f'<polyline points="{" ".join(f"{X(sm):.1f},{Y(a):.1f}" for _, sm, a in pts)}" fill="none" stroke="{color}" stroke-width="1.5" stroke-opacity="0.6"/>')
    for r in rows:
        if r["text"] == t: dg.marker(svg, shape, X(r["split_match"]), Y(r["acc"]), color, f"{label}, {r['share']}% draw {r['draw']} seed {r['seed']}: split {r['split_match']:.3f}, accuracy {r['acc']:.3f}")
    for sh, sm, a in pts: svg.text(X(sm), Y(a) - 11 if t == "t580" else Y(a) + 20, f"{sh}%", size=9, anchor="middle", tabular=True)
    b = summ["break_point"][t]
    if b is not None: print(f"{label}: break point {b:.3f}")
    print(label, " ".join(f"{sh}%: split {sm:.3f} acc {a:.3f}" for sh, sm, a in pts))
b = summ["break_point"]["t580"]
if b is not None: dg.callout(svg, X(b), Y(.60), f"T580 break point {b:.3f}", dx=-60, dy=-70)
dg.better_hint(svg, X0, Y0, PW, PH, "corner", label="better")
height = dg.footnote(svg, ["scripts/t645_solve.py", "T347 Rust solver, order 5, 1M moves x 128 restarts", "labels: share of wrong types given mdl's split"], dg.host_specs(), [], Y0 + PH + 60,
                     "https://github.com/nmoinvaz/voynich-log")
(out / "t645.svg").write_text(svg.finish(height))
