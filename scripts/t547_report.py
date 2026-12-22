"""T547 report and graph from t547.json. Usage: t547_report.py REPO BIBLES WORK DL OUTDIR (results/t547)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

out = Path(sys.argv[5]); R = json.load(open(out / "t547.json")); V = R["voynich"]
T544 = json.load(open(out.parent / "t544/t544.json"))["runs"]
SEEDS, FIT, OLD = range(690, 695), range(480, 483), range(660, 665)
k = R["chosen"]
new = {L: [R["runs"][f"verdict|{L}|{k}|{s}"] for s in SEEDS] for L in "BA"}
grid = {c: [R["runs"][f"grid|B|{c}|{s}"] for s in FIT] for c in (2, 3)}
old = {L: [T544[f"verdict|{L}|0.85|0.1|{s}"] for s in OLD] for L in "BA"}
oldfit = [T544[f"grid|B|0.85|0.1|{s}"] for s in FIT]
med = lambda xs, f: statistics.median(f(x) for x in xs)
COLS = (("Reader", lambda y: y["recovered"], "{:.2%}"), ("Types per 10k", lambda y: y["t448"]["types"], "{:,.0f}"),
        ("Word-length CV", lambda y: y["t448"]["CV"], "{:.3f}"), ("Split share", lambda y: y["split"], "{:.1%}"),
        ("Singletons", lambda y: y["gates"]["single"], "{:.1%}"), ("Edge excess (T448)", lambda y: y["t448"]["edge"], "{:+.3f}"),
        ("R", lambda y: y["t448"]["R"], "{:.2f}"), ("T529 ratio", lambda y: y["t529"]["ratio"], "{:.2f}"),
        ("Regular-join share", lambda y: y["join"], "{:.1%}"), ("T448 missed", lambda y: len(y["misses"]), "{:g}"))
GATES = (("Edge MI excess", "edge", "{:+.3f}"), ("Singletons", "single", "{:.1%}"), ("H1 chars", "h1c", "{:.3f}"),
         ("H1 glyphs", "h1g", "{:.3f}"), ("h2 chars", "h2c", "{:.3f}"), ("h2 glyphs", "h2g", "{:.3f}"), ("Tokens", "tokens", "{:,.0f}"))
head = lambda first, cols: ["", f"| {first} | " + " | ".join(c[0] for c in cols) + " |", "|---|" + "---:|" * len(cols)]


def voy(L, name):
    cell = {"Reader": "-", "T448 missed": "-"}
    return f"| {name} | " + " | ".join(cell.get(n) or fm.format(f(V[L])) for n, f, fm in COLS) + " |"


row = lambda name, xs: f"| {name} | " + " | ".join(fm.format(med(xs, f)) for _, f, fm in COLS) + " |"
md = ["## T547: the scribe never joins more than a few half-word units", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. T544's scribe at "
      "p_w .85, p_h .1 with a forced space once the word under the pen holds k half-units (a whole-word unit counts 2). "
      f"Chosen on B: k {k}. Plan: `plan.md`; controls: `controls.md`.",
      "", "### Fit, B, seeds 480-482 (medians)", *head("Cap", COLS), voy("B", "Voynich B")]
md += [row(f"k {c}", grid[c]) for c in (2, 3)] + [row("unbounded (T544)", oldfit)]
for L in "BA":
    md += ["", f"### Section {L}, seeds 690-694", *head("Text", COLS), voy(L, f"Voynich {L}")]
    md += [row(f"Seed {s}", [x]) for s, x in zip(SEEDS, new[L])] + [row(f"Median, k {k}", new[L]), row("T544 median (660-664)", old[L])]
md += ["", "### `gates.py` measures (medians)", *head("Text", GATES)]
for L in "BA":
    for name, xs in ((f"Voynich {L}", [V[L]]), (f"{L}, k {k}", new[L]), (f"{L}, T544", old[L])):
        md.append(f"| {name} | " + " | ".join(fm.format(med(xs, lambda y: y["gates"][g])) for _, g, fm in GATES) + " |")
for L in "BA":
    md += ["", f"### T448 traits, section {L}", "", "| Trait | Voynich | " + " | ".join(map(str, SEEDS)) + " | Seeds matching |",
           "|---|---:|" + "---:|" * 6]
    for t in T448.KEYS:
        md.append(f"| {SC.LABEL[t]} | {SC.fmt(t, V[L]['t448'][t])} | "
                  + " | ".join(SC.fmt(t, x["t448"][t]) + (" ✗" if t in x["misses"] else "") for x in new[L])
                  + f" | {sum(t not in x['misses'] for x in new[L])}/5 |")


def dist(pens, kind, lo, hi=99):
    return statistics.median(sum(v for n, v in p[kind].items() if lo <= int(n) <= hi) / p["tokens"] for p in pens)


for kind, title in (("half units", "Half-units per written word (whole-word unit = 2)"),
                    ("pieces", "Pieces per written word, as T544 counted (whole-word unit = 1)")):
    md += ["", f"### {title}, medians", "", "| Text | Written words | 1 | 2 | 3 | 4 | 5 | 6+ |", "|---|" + "---:|" * 7]
    for L in "BA":
        for name, pens in ((f"{L}, k {k}", [x["pen"] for x in new[L]]), (f"{L}, T544", [R["t544"][f"{L}|{s}"]["pen"] for s in OLD])):
            md.append(f"| {name} | {med(pens, lambda p: p['tokens']):,.0f} | "
                      + " | ".join(f"{dist(pens, kind, n, n):.1%}" for n in range(1, 6)) + f" | {dist(pens, kind, 6):.1%} |")
md += ["", "### Forced spaces (medians of the verdict seeds)", "",
       "| Section | Forced after a part | Forced before a whole word | Pairs split | Spaces dropped |", "|---|" + "---:|" * 4]
for L in "BA":
    md.append(f"| {L} | " + " | ".join(f"{med(new[L], lambda y: y['pen'].get(n, 0)):,.0f}"
                                     for n in ("forced", "forced before a whole word", "pair split", "no space")) + " |")
md += ["", "## Verdict", "", "| Check | B | B passes | A | A passes |", "|---|---:|---|---:|---|"]
for name, x, ok, fm in (("Types per 10k within 10%", "types", "types_ok", "{:,.0f}"), ("Word-length CV in band", "cv", "cv_ok", "{:.3f}"),
                        ("Split share within 25%", "split", "split_ok", "{:.1%}"), ("Singletons within 10%", "single", "single_ok", "{:.1%}"),
                        ("Median misses (B <= 2, A <= 3)", "misses", "misses_ok", "{:g}")):
    md.append(f"| {name} | " + " | ".join(f"{fm.format(R['checks'][L][x])} | {'yes' if R['checks'][L][ok] else 'no'}" for L in "BA") + " |")
md += ["", f"Lowest recovery over the ten verdict texts: {min(x['recovered'] for L in 'BA' for x in new[L]):.2%}. "
       f"Caps eligible on B fit: {R['eligible']}. Caps with types within 25%: {R['types_within_quarter']}.",
       "", f"Verdict: **{R['verdict']}**", "", "Graph: `t547.svg` (`scripts/t547_report.py`)."]
reading = out / "reading.md"
(out / "t547.md").write_text("\n".join(md) + "\n" + ("\n" + reading.read_text() if reading.exists() else ""))
print("\n".join(md))

svg = dg.Svg(760)
dg.caption(svg, 16, 24, "Capping joined half-word units",
           "Dots: single texts. k 2 and 3 in B: fit seeds; the chosen k also on fresh seeds. A was run only at the chosen k.")
dg.legend(svg, 740, 62, [("cipher B", dg.SERIES[0]), ("cipher A", dg.SERIES[1])])
NAMES = ["k 2 (B fit)", "k 3 (B fit)", f"k {k} (690-694)", "unbounded (T544)"]
cols = [{"B": grid[2]}, {"B": grid[3]}, new, old]
PX, W, PH = 80, 560, 190
for p, (title, label, f, lim, fm) in enumerate((
        ("Word types per 10k tokens", "types per 10k", lambda y: y["t448"]["types"], (1500, 4000), "{:,.0f}"),
        ("Word-length coefficient of variation", "CV (signs)", lambda y: y["t448"]["CV"], (.25, .6), "{:.2f}"),
        ("Split share of one-off word types", "split share (%)", lambda y: y["split"], (0, .7), "{:.0%}"))):
    top = 100 + p * (PH + 80)
    svg.text(PX, top - 8, title, size=11, fill=dg.INK)
    X, Y = dg.axes(svg, PX, top, W, PH, (-.5, 3.5), lim, "cap on half-units per written word", label,
                   xfmt=lambda v: "", yfmt=lambda v, fm=fm: fm.format(v))
    for i, name in enumerate(NAMES):
        svg.text(X(i), top + PH + 14, name, size=10, anchor="middle")
    vals = {L: f(V[L]) for L in "BA"}
    for L, col in (("B", dg.SERIES[0]), ("A", dg.SERIES[1])):
        svg.line(PX, Y(vals[L]), PX + W, Y(vals[L]), col, 1.5)
        dy = 4 + (7 if vals[L] < vals["A" if L == "B" else "B"] else -7)
        svg.text(PX + W + 4, Y(vals[L]) + dy, f"Voynich {L}", size=10)
    for i, d in enumerate(cols):
        for L, col, shift in (("B", dg.SERIES[0], -.1), ("A", dg.SERIES[1], .1)):
            for j, y in enumerate(d.get(L, [])):
                dg.marker(svg, "circle" if L == "B" else "square", X(i + shift + (j - (len(d[L]) - 1) / 2) * .03), Y(f(y)),
                          col, f"{NAMES[i]}, {L}: {fm.format(f(y))}")
    dg.callout(svg, X(1.9), Y(med(new["B"], f)), f"B median {fm.format(med(new['B'], f))}", dx=-70, dy=-34 if p != 1 else 34)
height = dg.footnote(svg, ["scripts/t547_unit_cap.py; results/t544", "Latin Bible, first 56,000 letters",
                           "seeds: fit 480-482, verdict 690-694, T544 660-664"], dg.host_specs(),
                     ["not a blind design: the cap was proposed after T544's word lengths were seen"], 100 + 3 * PH + 2 * 80 + 40,
                     "github.com/nmoinvaz/voynich-log")
(out / "t547.svg").write_text(svg.finish(height))
