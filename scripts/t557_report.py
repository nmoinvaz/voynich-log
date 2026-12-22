"""T557 report and graph from t557.json. Usage: t557_report.py REPO BIBLES WORK DL OUTDIR (results/t557)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

out = Path(sys.argv[5]); R = json.load(open(out / "t557.json")); V = R["voynich"]
P44 = json.load(open(out.parent / "t544/t544.json"))["runs"]
P46 = json.load(open(out.parent / "t546/t546.json"))["runs"]
SEEDS, FIT, ARMS = range(750, 755), range(480, 483), ("inside", "between")
CELLS = {"inside": [(.95, .1), (.95, .3), (.5, .1), (.5, .3)], "between": [(.95, .1), (.95, .3), (.85, .1), (.85, .3)]}
chosen = {m: tuple(R["arms"][m]["chosen"]) for m in ARMS}
new = {m: {L: [R["runs"][f"verdict|{m}|{L}|{c[0]}|{c[1]}|{s}"] for s in SEEDS] for L in "BA"} for m, c in chosen.items()}
grid = {m: {c: [R["runs"][f"grid|{m}|B|{c[0]}|{c[1]}|{s}"] for s in FIT] for c in CELLS[m]} for m in ARMS}
OLD = {"T544 (blind both)": {L: [P44[f"verdict|{L}|0.85|0.1|{s}"] for s in range(660, 665)] for L in "BA"},
       "T546 half (glyph both)": {L: [P46[f"verdict|half|{L}|0.95|0.1|{s}"] for s in range(680, 685)] for L in "BA"},
       "T546 cell (none inside)": {L: [P46[f"verdict|cell|{L}|0.85|0.3|{s}"] for s in range(680, 685)] for L in "BA"}}
med = lambda xs, f: statistics.median(f(x) for x in xs)
COLS = (("Reader", lambda y: y["recovered"], "{:.2%}"), ("Edge MI excess", lambda y: y["gates"]["edge"], "{:+.3f}"),
        ("R", lambda y: y["t448"]["R"], "{:.3f}"), ("Split share", lambda y: y["split"], "{:.1%}"),
        ("Singletons", lambda y: y["gates"]["single"], "{:.1%}"), ("Types per 10k", lambda y: y["t448"]["types"], "{:,.0f}"),
        ("Word-length CV", lambda y: y["t448"]["CV"], "{:.3f}"), ("T529 ratio", lambda y: y["t529"]["ratio"], "{:.2f}"),
        ("T448 missed", lambda y: len(y["misses"]), "{:g}"))
cell = lambda v, fm: "-" if v is None else fm.format(v)
head = lambda first: ["", f"| {first} | " + " | ".join(c[0] for c in COLS) + " |", "|---|" + "---:|" * len(COLS)]
voy = lambda L: f"| Voynich {L} | " + " | ".join("-" if n in ("Reader", "T448 missed") else cell(f(V[L]), fm)
                                                for n, f, fm in COLS) + " |"


def row(name, xs):
    vals = ([f(x) for x in xs] for _, f, _ in COLS)
    return f"| {name} | " + " | ".join(cell(None if None in v else statistics.median(v), c[2]) for v, c in zip(vals, COLS)) + " |"


md = ["## T557: which pen lift drives edge coupling, between table entries or inside them", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. T546's scribe with the "
      "glyph rule (final set " + " ".join(R["final"]) + ") at one boundary only. **inside**: blind between entries (p_w .85), "
      "by the prefix half's last glyph at the meeting point. **between**: by the entry's last glyph between entries, blind "
      "inside (p_h .1). Plan and rule: `plan.md`. Controls: `controls.md`.", "",
      f"Verdict: **{R['verdict']}**. " + " ".join(f"Arm {m} {'passes' if R['arms'][m]['passes'] else 'does not pass'} "
      f"(chosen p_f {chosen[m][0]}, p_o {chosen[m][1]}{'' if R['arms'][m]['eligible'] else ', no eligible cell'})." for m in ARMS),
      "", "### Rule checks, seeds 750-754", "",
      "| Arm | Section | Edge in band (>= 4/5) | R in band (>= 4/5) | Median split share | Voynich | Within 25% |",
      "|---|---|---:|---:|---:|---:|---|"]
for m in ARMS:
    for L in "BA":
        c = R["arms"][m]["checks"][L]
        md.append(f"| {m} | {L} | {c['edge']}/5 | {c['R']}/5 | {c['split']:.1%} | {V[L]['split']:.1%} | {'yes' if c['split_ok'] else 'no'} |")
md += ["", "### Medians against earlier scribes"]
for L in "BA":
    md += head(f"Section {L}") + [voy(L)] + [row(n, x[L]) for n, x in OLD.items()] + [row(f"T557 {m}", new[m][L]) for m in ARMS]
for m in ARMS:
    md += ["", f"## Arm {m}", "", "### Grid, B, seeds 480-482 (medians)", *head("p_f, p_o"), voy("B")]
    md += [row(f"{a}, {b}" + (" (chosen)" if (a, b) == chosen[m] else ""), grid[m][a, b]) for a, b in CELLS[m]]
    for L in "BA":
        md += ["", f"### Section {L}, seeds 750-754", *head("Text"), voy(L)]
        md += [row(f"Seed {s}", [x]) for s, x in zip(SEEDS, new[m][L])] + [row("Median", new[m][L])]
    for L in "BA":
        md += ["", f"### T448 traits, arm {m}, section {L}", "",
               "| Trait | Voynich | " + " | ".join(map(str, SEEDS)) + " | Seeds matching |", "|---|---:|" + "---:|" * 6]
        for k in T448.KEYS:
            md.append(f"| {SC.LABEL[k]} | {SC.fmt(k, V[L]['t448'][k])} | " +
                      " | ".join(SC.fmt(k, x["t448"][k]) + ("" if k not in x["misses"] else " ✗") for x in new[m][L])
                      + f" | {sum(k not in x['misses'] for x in new[m][L])}/5 |")
md += ["", "Graph: `t557.svg` (`scripts/t557_report.py`)."]
reading = out / "reading.md"
(out / "t557.md").write_text("\n".join(md) + "\n" + ("\n" + reading.read_text() if reading.exists() else ""))
print("\n".join(md))

ALL = {**OLD, "T557 inside": new["inside"], "T557 between": new["between"]}
NAMES = (("T544", "blind both"), ("T546 half", "glyph both"), ("T546 cell", "glyph between,"),
         ("T557 inside", "glyph inside"), ("T557 between", "glyph between"))
W, PW, PH, TOP = 900, 780, 200, 100
svg = dg.Svg(W)
dg.caption(svg, 16, 24, "Edge coupling, R and split share by where the pen lift follows the glyph",
           "Dots: single texts, five seeds each. Lines: the Voynich. T546 cell never lifts inside an entry.")
dg.legend(svg, 880, 62, [("cipher B / Voynich B", dg.SERIES[0]), ("cipher A / Voynich A", dg.SERIES[1])])
PANELS = (("Edge MI excess between words", "edge MI excess (bits)", lambda y: y["gates"]["edge"], (0, .5), "{:.2f}"),
          ("R: edge coupling over within-word coupling", "R", lambda y: y["t448"]["R"], (0, .28), "{:.2f}"),
          ("Split share of one-off word types", "split share (%)", lambda y: y["split"], (0, .6), "{:.0%}"))
for p, (title, label, f, lim, yfmt) in enumerate(PANELS):
    top = TOP + p * (PH + 70)
    svg.text(62, top - 8, title, size=11, fill=dg.INK)
    X, Y = dg.axes(svg, 62, top, PW, PH, (-.5, len(NAMES) - .5), lim, "scribe", label, xfmt=lambda v: "",
                   yfmt=lambda v, yfmt=yfmt: yfmt.format(v))
    for i, (a, b) in enumerate(NAMES):
        svg.text(X(i), top + PH + 14, a, size=10, anchor="middle")
        svg.text(X(i), top + PH + 26, b.rstrip(","), size=10, anchor="middle")
    for L, col, shape, shift in (("B", dg.SERIES[0], "circle", -.12), ("A", dg.SERIES[1], "square", .12)):
        v = f(V[L]); svg.line(62, Y(v), 62 + PW, Y(v), col, 1.5)
        svg.text(62 + PW + 3, Y(v) + 4, f"Voy. {L}", size=10)
        for i, d in enumerate(ALL.values()):
            for k, y in enumerate(d[L]):
                dg.marker(svg, shape, X(i + shift + (k - 2) * .04), Y(f(y)), col, f"{NAMES[i][0]}, {L}: {f(y):.3f}")
height = dg.footnote(svg, ["scripts/t557_lift_boundary.py; t544 and t546 results", "Latin Bible, first 56,000 letters",
                           "seeds: T544 660-664, T546 680-684, T557 750-754"], dg.host_specs(),
                     ["not a blind design: the question came from T544 and T546 results"], TOP + 3 * (PH + 70) + 6,
                     "github.com/nmoinvaz/voynich-log")
(out / "t557.svg").write_text(svg.finish(height))
