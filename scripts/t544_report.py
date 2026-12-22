"""T544 report and graph from t544.json. Usage: t544_report.py REPO BIBLES WORK DL OUTDIR (results/t544)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

out = Path(sys.argv[5]); R = json.load(open(out / "t544.json")); V = R["voynich"]
load = lambda n: json.load(open(out.parent / f"{n}/{n}.json"))["runs"]
P35, P39 = load("t535"), load("t539")
SEEDS, FIT = range(660, 665), range(480, 483)
CELLS = [(.85, .1), (.85, .2), (.7, .1), (.7, .2)]
pw, ph = R["chosen"]
new = {L: [R["runs"][f"verdict|{L}|{pw}|{ph}|{s}"] for s in SEEDS] for L in "BA"}
grid = {c: [R["runs"][f"grid|B|{c[0]}|{c[1]}|{s}"] for s in FIT] for c in CELLS}
old = {"T535": {L: [P35[f"full|{L}|{s}"] for s in range(610, 615)] for L in "BA"},
       "T539": {L: [P39[f"{L}|{s}"] for s in range(630, 635)] for L in "BA"}}
med = lambda xs, f: statistics.median(f(x) for x in xs)
COLS = (("Reader", lambda y: y["recovered"], "{:.2%}"), ("Edge MI excess", lambda y: y["gates"]["edge"], "{:+.3f}"),
        ("Singletons", lambda y: y["gates"]["single"], "{:.1%}"), ("h2 chars", lambda y: y["gates"]["h2c"], "{:.3f}"),
        ("h2 glyphs", lambda y: y["gates"]["h2g"], "{:.3f}"), ("Split share", lambda y: y["split"], "{:.1%}"),
        ("T529 ratio", lambda y: y["t529"]["ratio"], "{:.2f}"), ("Regular-join share", lambda y: y["join"], "{:.1%}"),
        ("Types per 10k", lambda y: y["t448"]["types"], "{:,.0f}"), ("T448 missed", lambda y: len(y["misses"]), "{:g}"))
head = lambda first: ["", f"| {first} | " + " | ".join(c[0] for c in COLS) + " |", "|---|" + "---:|" * len(COLS)]


def voy(L, name):
    x = V[L]
    cell = {"Reader": "-", "T448 missed": "-"}
    return f"| {name} | " + " | ".join(cell.get(n) or fm.format(f(x)) for n, f, fm in COLS) + " |"


row = lambda name, xs: f"| {name} | " + " | ".join(fm.format(med(xs, f)) for _, f, fm in COLS) + " |"
md = ["## T544: the scribe lifts his pen between half-word units", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. T539's scribe (r2, "
      "m .25, s 2, edge-keeping strict r .05, h .4, f 0) with a space after a whole word or suffix half at chance p_w "
      f"and after a prefix half at chance p_h. Chosen on B: p_w {pw}, p_h {ph}. Plan: `plan.md`; controls: `controls.md`.",
      "", "### Grid, B, seeds 480-482 (medians)", *head("p_w, p_h"), voy("B", "Voynich B")]
md += [row(f"{w}, {h}", grid[w, h]) for w, h in CELLS]
for L in "BA":
    md += ["", f"### Section {L}, seeds 660-664", *head("Text"), voy(L, f"Voynich {L}")]
    md += [row(f"Seed {s}", [x]) for s, x in zip(SEEDS, new[L])] + [row("Median", new[L])]
for L in "BA":
    md += ["", f"### T448 traits, section {L}", "", "| Trait | Voynich | " + " | ".join(map(str, SEEDS)) + " | Seeds matching |",
           "|---|---:|" + "---:|" * 6]
    for k in T448.KEYS:
        md.append(f"| {SC.LABEL[k]} | {SC.fmt(k, V[L]['t448'][k])} | " + " | ".join(SC.fmt(k, x["t448"][k]) + ("" if k not in x["misses"] else " ✗") for x in new[L])
                  + f" | {sum(k not in x['misses'] for x in new[L])}/5 |")
md += ["", "### Written words (medians of the verdict seeds)", "",
       "| Section | Written words | 1 half-unit | 2 | 3 | 4+ | Spaces dropped | Pairs split | Pen could not lift |", "|---|" + "---:|" * 8]
for L in "BA":
    share = lambda n: med(new[L], lambda y: y["pen"]["half units"].get(str(n), 0) / y["pen"]["tokens"])
    md.append(f"| {L} | {med(new[L], lambda y: y['pen']['tokens']):,.0f} | {share(1):.1%} | {share(2):.1%} | {share(3):.1%} | "
              f"{med(new[L], lambda y: y['pen']['four or more']):.1%} | {med(new[L], lambda y: y['pen']['no space']):,.0f} | "
              f"{med(new[L], lambda y: y['pen']['pair split']):,.0f} | {med(new[L], lambda y: y['pen'].get('no meeting point', 0)):,.0f} |")
md += ["", "## Verdict", "", "| Check | B | B passes | A | A passes |", "|---|---:|---|---:|---|"]
for name, k, ok, fm in (("Split share within 25%", "split", "split_ok", "{:.1%}"), ("Singletons within 10%", "single", "single_ok", "{:.1%}"),
                        ("T529 ratio 0.8-1.3", "ratio", "ratio_ok", "{:.2f}"), ("Regular-join share within 25%", "join", "join_ok", "{:.1%}"),
                        ("Median misses (B <= 1, A <= 2)", "misses", "misses_ok", "{:g}")):
    md.append(f"| {name} | " + " | ".join(f"{fm.format(R['checks'][L][k])} | {'yes' if R['checks'][L][ok] else 'no'}" for L in "BA") + " |")
md += ["", f"Lowest recovery over the ten verdict texts: {min(x['recovered'] for L in 'BA' for x in new[L]):.2%}. "
       f"Cells with split share within 50% and the reader at 99% or more: {len(R['within_half'])} of 4.", "", f"Verdict: **{R['verdict']}**", "",
       "Graph: `t544.svg` (`scripts/t544_report.py`)."]
READING = """
## Reading (exploratory, decides nothing)

- Split share and singletons now pass in both sections: split share B 42.5% against 41.2%, A 31.0% against 33.2%; singletons B 72.5% against 67.9%, A 74.0% against 68.8%. T539 had 10.3%/5.9% and 51.6%/58.4%.
- The T529 ratio stays low (0.71 in both, 0.8 needed). Irregular one-off words still split less often than regular ones.
- The regular-join share rises from 1.4% to 5.0% (B) and 5.5% (A), short of 6.8% and 8.2%. B misses its bar by little.
- The cost is elsewhere. Types per 10k overshoot (B 3,585 against 2,307), edge MI excess and R are too high, and word-length CV is too wide (B 0.52 against 0.35). The end lock falls (B 0.62 against 0.81), though it stays inside the trait band. Median misses are 4 in both sections against 1 and 3 in T539.
- h2 moves away from the Voynich (B characters 2.34 against 2.00; T539 2.19).
- More p_h raises split share and the regular-join share but not the T529 ratio. Less p_w raises types, singletons and misses.
"""
(out / "t544.md").write_text("\n".join(md) + "\n\n" + READING)
print("\n".join(md))

NAMES = [("T535", "f .08"), ("T539", "f 0"), *((f"{w:g}".lstrip("0") + " / " + f"{h:g}".lstrip("0"), "B fit") for w, h in CELLS), ("660-664", "verdict")]
svg = dg.Svg(900)
dg.caption(svg, 16, 24, "Lifting the pen between half-word units: split words and one-off words",
           "Dots: single texts. Columns 3-6: p_w / p_h on Section B; last column: the chosen cell on fresh seeds.")
dg.legend(svg, 880, 62, [("cipher B", dg.SERIES[0]), ("cipher A", dg.SERIES[1])])
PX, W, PH = 80, 720, 230
for p, (title, label, f, vf, lim) in enumerate((
        ("Split share of one-off word types", "split share (%)", lambda y: y["split"], lambda x: x["split"], (0, .6)),
        ("Singletons: word types used once", "singletons (% of types)", lambda y: y["gates"]["single"], lambda x: x["gates"]["single"], (.45, .85)))):
    top = 100 + p * (PH + 90)
    svg.text(PX, top - 8, title, size=11, fill=dg.INK)
    X, Y = dg.axes(svg, PX, top, W, PH, (-.5, len(NAMES) - .5), lim, "scribe: earlier runs, then p_w / p_h", label, xfmt=lambda v: "", yfmt=lambda v: f"{v:.0%}")
    for i, (a, b) in enumerate(NAMES):
        svg.text(X(i), top + PH + 14, f"{a} {b}" if i < 2 or i == len(NAMES) - 1 else a, size=10, anchor="middle")
    for L, col, dy in (("B", dg.SERIES[0], -4), ("A", dg.SERIES[1], 12)):
        v = vf(V[L]); svg.line(PX, Y(v), PX + W, Y(v), col, 1.5)
        svg.text(PX + W + 4, Y(v) + (dy if p == 0 else {"B": 10, "A": -2}[L]), f"Voynich {L}", size=10)
    cols = [old["T535"], old["T539"], *({"B": grid[c]} for c in CELLS), new]
    for i, d in enumerate(cols):
        for L, col, shift in (("B", dg.SERIES[0], -.12), ("A", dg.SERIES[1], .12)):
            for k, y in enumerate(d.get(L, [])):
                dg.marker(svg, "circle" if L == "B" else "square", X(i + shift + (k - (len(d[L]) - 1) / 2) * .035), Y(f(y)), col,
                          f"{NAMES[i][0]} {NAMES[i][1]}, {L}: {f(y):.1%}")
    i = 2 + CELLS.index((pw, ph))
    dg.callout(svg, X(i - .12), Y(med(grid[pw, ph], f)), f"chosen: {med(grid[pw, ph], f):.1%}", dx=-40, dy=-52 if p == 0 else 48)
height = dg.footnote(svg, ["scripts/t544_unit_spaces.py; t535, t539 results", "Latin Bible, first 56,000 letters",
                           "seeds: T535 610-614, T539 630-634, T544 480-482 and 660-664"], dg.host_specs(),
                     ["not a blind design: every earlier part was chosen after its own runs"], 100 + 2 * PH + 90 + 50, "github.com/nmoinvaz/voynich-log")
(out / "t544.svg").write_text(svg.finish(height))
