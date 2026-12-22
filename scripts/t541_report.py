"""T541 report and graph from t541.json. Usage: t541_report.py REPO BIBLES WORK DL OUTDIR (results/t541)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

out = Path(sys.argv[5]); R = json.load(open(out / "t541.json")); V = R["voynich"]; best = R["chosen"]
F_GRID, FIT, SEEDS = (.08, .15, .25), range(480, 483), range(640, 645)
run = lambda a, L, f, s: R["runs"][f"{a}|{L}|{f}|{s}"]
new = {L: [run("verdict", L, best, s) for s in SEEDS] for L in "BA"}
med = lambda xs, f: statistics.median(f(x) for x in xs)
e = lambda x: x["joins"]["eligible"] / x["joins"]["drawn"]
r2 = lambda v: "abstain" if v is None else f"{v:.2f}"

COLS = (("Edge MI excess", lambda y: y["gates"]["edge"], "{:+.3f}"), ("Singletons", lambda y: y["gates"]["single"], "{:.1%}"),
        ("h2 chars", lambda y: y["gates"]["h2c"], "{:.3f}"), ("h2 glyphs", lambda y: y["gates"]["h2g"], "{:.3f}"),
        ("Split share", lambda y: y["split"], "{:.1%}"), ("T529 ratio", lambda y: y["t529"]["ratio"], "{:.2f}"),
        ("Types per 10k", lambda y: y["t448"]["types"], "{:,.0f}"))
md = ["## T541: run together only where the join makes a well-formed word", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. T535's scribe (r2, m .25, "
      "s 2, edge-keeping strict r .05, h .4) joining two words only where the joined form is slot-regular. Plan: `plan.md`; "
      "controls: `controls.md`; numbers: `t541.json`.",
      "", "### Grid, B, seeds 480-482 (medians; reader is the lowest)", "",
      "| Join rule | f | Reader | Eligible pairs | Joins per text | Split share | Singletons | T529 ratio | Types per 10k |",
      "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
for arm, name in (("regular", "Regular only"), ("free", "Unrestricted")):
    for f in F_GRID:
        xs = [run(arm, "B", f, s) for s in FIT]
        md.append(f"| {name} | {f:.2f} | {min(x['recovered'] for x in xs):.2%} | {med(xs, e):.2%} | {med(xs, lambda x: x['joins']['made']):g} | "
                  f"{med(xs, lambda x: x['split']):.1%} | {med(xs, lambda x: x['gates']['single']):.1%} | "
                  f"{r2(med(xs, lambda x: x['t529']['ratio']))} | {med(xs, lambda x: x['t448']['types']):,.0f} |")
md += ["", f"Chosen f: {best:.2f}."]
for L in "BA":
    md += ["", f"### Section {L}, seeds 640-644, f {best:.2f}", "",
           "| Text | Reader | Eligible pairs | Joins | " + " | ".join(c[0] for c in COLS) + " | T448 missed |", "|---|" + "---:|" * (len(COLS) + 4)]
    cells = lambda x, g: " | ".join(fm.format(g(x, k)) for _, k, fm in COLS)
    md.append(f"| Voynich {L} | - | - | - | {cells(V[L], lambda x, k: k(x))} | - |")
    md += [f"| Seed {s} | {x['recovered']:.2%} | {e(x):.2%} | {x['joins']['made']} | {cells(x, lambda x, k: k(x))} | {len(x['misses'])} |"
           for s, x in zip(SEEDS, new[L])]
    md.append(f"| Median | {med(new[L], lambda x: x['recovered']):.2%} | {med(new[L], e):.2%} | {med(new[L], lambda x: x['joins']['made']):g} | "
              f"{cells(new[L], med)} | {med(new[L], lambda x: len(x['misses'])):g} |")
for L in "BA":
    md += ["", f"### T448 traits, section {L}", "", "| Trait | Voynich | " + " | ".join(map(str, SEEDS)) + " | Seeds matching |",
           "|---|---:|" + "---:|" * 6]
    for k in T448.KEYS:
        md.append(f"| {SC.LABEL[k]} | {SC.fmt(k, V[L]['t448'][k])} | " + " | ".join(SC.fmt(k, x["t448"][k]) + ("" if k not in x["misses"] else " ✗") for x in new[L])
                  + f" | {sum(k not in x['misses'] for x in new[L])}/5 |")
md += ["", "## Verdict", "", "| Check | B | A |", "|---|---:|---:|"]
ck = R["checks"]
for name, k, fm in (("Split share within 25%", "split", "{:.1%}"), ("Singletons within 10%", "single", "{:.1%}"),
                    ("T529 ratio 0.8-1.3", "ratio", "{:.2f}"), ("Median misses (B <= 1, A <= 2)", "misses", "{:g}")):
    md.append(f"| {name} | " + " | ".join(f"{fm.format(ck[L][k])}, {'pass' if ck[L][k + '_ok'] else 'fail'}" for L in "BA") + " |")
md += ["", "Median B split share on the grid: " + ", ".join(f"f {float(f):.2f} {v:.1%}" for f, v in R["fit_split"].items())
       + f" (refuted if none is within 50% of {V['B']['split']:.1%}).", "", f"Verdict: **{R['verdict']}**", "", "Graph: `t541.svg`."]
(out / "t541.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

# graph: split share and singletons against f
T539 = json.load(open(out.parent / "t539/t539.json"))["runs"]
zero = [T539[f"B|{s}"] for s in range(630, 635)]
svg = dg.Svg(900)
dg.caption(svg, 16, 24, "Joining only well-formed words barely runs any words together",
           "Section B, median of 3 seeds (f 0: T539, 5 seeds). Dashed line: Voynich B.")
for j, (shape, name) in enumerate((("circle", "Unrestricted joins"), ("square", "Regular joins only"))):
    dg.marker(svg, shape, 76 + 150 * j, 64, dg.SERIES[j], name); svg.text(88 + 150 * j, 68, name, size=11, fill=dg.INK)
for i, (label, g, top, v) in enumerate((("split share of one-off words (%)", lambda x: x["split"], 60, V["B"]["split"]),
                                         ("one-off word types (%)", lambda x: x["gates"]["single"], 80, V["B"]["gates"]["single"]))):
    x0, y0, W, H = 70 + 440 * i, 90, 330, 250
    X, Y = dg.axes(svg, x0, y0, W, H, (-.01, .26), (0, top), "fusion chance f", label, xfmt=lambda t: f"{t:.2f}")
    for k in range(0, 33, 2): svg.line(x0 + W * k / 33, Y(100 * v), x0 + W * (k + 1) / 33, Y(100 * v), dg.INK, 1.5)
    if i == 0: dg.better_hint(svg, x0, y0, W, H, "inside", label="closer")
    svg.text(x0 + 4, Y(100 * v) - 6, f"Voynich {v:.1%}", size=11, fill=dg.INK)
    for j, (arm, shape) in enumerate((("free", "circle"), ("regular", "square"))):
        pts = [(0, med(zero, g))] + [(f, med([run(arm, "B", f, s) for s in FIT], g)) for f in F_GRID]
        for (a, p), (b, q) in zip(pts, pts[1:]): svg.line(X(a), Y(100 * p), X(b), Y(100 * q), dg.SERIES[j], 2)
        for f, p in pts: dg.marker(svg, shape, X(f), Y(100 * p), dg.SERIES[j], f"f {f:.2f}: {p:.1%}")
        if i == 0 and arm == "regular": dg.callout(svg, X(f), Y(100 * p), f"{p:.1%} at f {f:.2f}", dx=-60, dy=24)
height = dg.footnote(svg, ["scripts/t541_regular_joins.py, T535's scribe", "Latin Bible, first 56,000 letters", "seeds 480-482; f 0 from T539 630-634"],
                     dg.host_specs(), [], 390)
(out / "t541.svg").write_text(svg.finish(height))
