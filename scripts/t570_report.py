"""T570 tables and graph. Usage: t570_report.py results/t570 REPO BIBLES DL"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]).resolve()
argv, sys.argv = sys.argv, ["", sys.argv[2], sys.argv[3], ".", sys.argv[4]]
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402
sys.argv = argv
load = lambda p: json.loads((out.parent / p).read_text())
G, H, VER, RES = (load(f"t570/{n}.json") for n in ("grid", "hidden", "verdict", "t570"))
T535, T565, T566 = load("t535/t535.json")["runs"], load("t565/verdict.json"), load("t566/verdict.json")
med, voy, K = statistics.median, RES["voynich"], RES["chosen"]

groups = [(f"B k {k}, {'descriptive' if k == 6 else 'fit'}", "B", [G[f"B_k{k}_seed{i}"] for i in range(480, 483)]) for k in (6, 4, 3)]
groups += [(f"{L} k {K}, verdict", L, [VER[f"{L}_k{K}_seed{i}"] for i in range(830, 835)]) for L in "BA"]
trait = lambda k: (lambda x: x["t448"][k][0] if k == "drift" else x["t448"][k])
gate = lambda k: (lambda x: x["gates"][k])


def table(cols, last=()):
    """cols: (head, getter, format); medians over each group's texts."""
    md = ["| Text | " + " | ".join(c[0] for c in cols) + " |", "|---|" + "---:|" * len(cols)]
    for L in "BA":
        md.append(f"| Voynich {L} | " + " | ".join(f.format(g(voy[L])) if h not in last else "-" for h, g, f in cols) + " |")
    for label, _, xs in groups:
        md.append(f"| {label} | " + " | ".join(f"{min(x['recovered'] for x in xs):.2%}" if h == "Reader, lowest" else f.format(med(map(g, xs)))
                                               for h, g, f in cols) + " |")
    return md


md = ["## T570: the chart sends common endings to the tables he seldom deals", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. r .05, h .4, f .08. "
      "Medians over seeds (fit 480-482, verdict 830-834); the reader is the lowest.", "",
      f"Verdict: **{RES['verdict']}**; picked k: {K}.", "",
      "| k | y | n | l | r | other |", "|---:|---|---|---|---|---|"]
md += [f"| {k} | " + " | ".join(c[g] for g in ("y", "n", "l", "r", "other")) + " |" for k, c in RES["charts"].items()]
md += ["", "### Vocabulary, h2, near-repeats and reader", ""]
md += table([("Types per 10k", trait("types"), "{:,.0f}"), ("Singletons", gate("single"), "{:.1%}"), ("Split share", lambda x: x["split"], "{:.1%}"),
             ("h2 chars", gate("h2c"), "{:.3f}"), ("h2 glyphs", gate("h2g"), "{:.3f}"), ("Near-repeat excess", lambda x: x["near"], "{:+.1%}"),
             ("Reader, lowest", None, "")], last=("Reader, lowest",))
md += ["", "### Edge and R", "", "| Text | Edge excess (gates) | of Voynich | Edge MI (T448) | R | Seeds with Edge MI in band | R in band | Both |",
       "|---|---:|---:|---:|---:|---:|---:|---:|"]
for L in "BA":
    md.append(f"| Voynich {L} | {voy[L]['gates']['edge']:+.3f} | 100% | {voy[L]['t448']['edge']:+.3f} | {voy[L]['t448']['R']:.3f} | - | - | - |")
for label, L, xs in groups:
    e = med(map(gate("edge"), xs))
    md.append(f"| {label} | {e:+.3f} | {e / voy[L]['gates']['edge']:.1%} | {med(map(trait('edge'), xs)):+.3f} | {med(map(trait('R'), xs)):.3f} | "
              + " | ".join(f"{sum(not set(ks) & set(x['missed']) for x in xs)}/{len(xs)}" for ks in (["edge"], ["R"], ["edge", "R"])) + " |")
md += ["", "### The 12 T448 traits", ""]
fmts = {"edge": "{:+.3f}", "R": "{:.2f}", "reset": "{:.2f}", "wordmi": "{:+.3f}", "near": "{:+.1%}", "oneedit": "{:.1%}",
        "halves": "{:+.3f}", "drift": "{:+.2f}", "types": "{:,.0f}", "MF": "{:+.3f}", "CV": "{:+.3f}", "Rlast": "{:+.3f}"}
md += table([(SC.LABEL[k], trait(k), fmts[k]) for k in T448.KEYS])
md += ["", "### Traits missed (of 12), per seed", "", "| Text | Misses, median | Per seed |", "|---|---:|---|"]
for label, _, xs in groups + [("B k 3, hidden seed 521", "B", list(H.values()))]:
    md.append(f"| {label} | {med(len(x['missed']) for x in xs):g} | " + "; ".join(", ".join(x["missed"]) or "none" for x in xs) + " |")
m, ratio = RES["medians"], RES["edge_ratio"]
md += ["", "## Verdict", "",
       f"- Refuted test (B fit edge excess below 70% at every k): k 4 {ratio['4']:.1%}, k 3 {ratio['3']:.1%}; met. "
       f"k 6 with the rule chart (descriptive): {ratio['6']:.1%}.",
       *(f"- {L}: Edge MI and R both in band on {m[L]['both']}/5; types {m[L]['types']:,.0f} ({m[L]['types'] / voy[L]['t448']['types'] - 1:+.1%}); "
         f"split share {m[L]['split']:.1%} ({m[L]['split'] / voy[L]['split'] - 1:+.1%}); median misses {m[L]['misses']:g}." for L in "BA"),
       f"- **{RES['verdict']}**.", "", "## Reading (exploratory, decides nothing)", "",
       "- The rule chart couples less than T566's redrawn chart at both k (B fit: k 4 48.8% against 69.8%, k 3 53.4% against 60.3%).",
       "- It couples less than r2 at six tables too (88.7% of Voynich B; r2 reaches 98% on T535's verdict seeds).",
       "- A table's rarity does not say which glyph it opens with. Among first-half and whole-word spellings, q opens 23 of 46 in "
       "gamma1 and 19 of 46 in alpha, against 3 or 4 in each beta table. r2 names gamma1 after y; the rule names it only after r at k 6.",
       "- So the y-to-q pairing that r2 drew may carry much of the coupling. Not tested here."]
(out / "t570.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

SCRIBES = [("T535", "6 tables, r2", {L: [T535[f"full|{L}|{s}"] for s in range(610, 615)] for L in "BA"}),
           ("T565", "4, r2 kept", {L: [T565[f"{L}_k4_seed{s}"] for s in range(800, 805)] for L in "BA"}),
           ("T566", "3, redrawn", {L: [T566[f"{L}_k3_seed{s}"] for s in range(810, 815)] for L in "BA"}),
           ("T570", f"{K}, by rule", {L: [VER[f"{L}_k{K}_seed{s}"] for s in range(830, 835)] for L in "BA"})]
COL = {"B": dg.SERIES[0], "A": dg.SERIES[1]}
svg = dg.Svg(860)
dg.caption(svg, 16, 24, "A chart written by rule does not keep the junction coupling with fewer tables",
           "Markers: median of five verdict seeds; small dots: each seed. Dashed: the Voynich, same color as its section.")
dg.legend(svg, 840, 62, [("section B", COL["B"]), ("section A", COL["A"])])
x, y, w, h = 76, 92, 720, 320
X, Y = dg.axes(svg, x, y, w, h, (.5, 4.5), (0, .28), "scribe (tables on the desk, chart)", "edge MI excess over shuffled (bits)",
               xfmt=lambda v: "", yfmt="{:.2f}".format)
for j, (name, desk, _) in enumerate(SCRIBES, 1): svg.text(X(j), y + h + 15, f"{name}: {desk}", size=11, anchor="middle")
for L in "BA":
    side, v = -14 if L == "B" else 14, voy[L]["gates"]["edge"]
    svg.add(f'<line x1="{x}" y1="{Y(v):.1f}" x2="{x + w}" y2="{Y(v):.1f}" stroke="{COL[L]}" stroke-width="1.5" stroke-dasharray="6 4"/>')
    svg.text(x + w - 4, Y(v) - 4, f"Voynich {L} {v:+.3f}", size=10, fill=dg.INK, anchor="end")
    for j, (name, _, texts) in enumerate(SCRIBES, 1):
        vals = [t["gates"]["edge"] for t in texts[L]]
        for val in vals: svg.add(f'<circle cx="{X(j) + side:.1f}" cy="{Y(val):.1f}" r="2" fill="{dg.INK_SOFT}"/>')
        dg.marker(svg, "circle", X(j) + side, Y(med(vals)), COL[L], f"{name} {L}: {med(vals):+.3f}")
        svg.text(X(j) + side + (-9 if L == "B" else 9), Y(med(vals)) + 4, f"{med(vals):+.3f}", size=10, fill=dg.INK,
                 anchor="end" if L == "B" else "start", tabular=True)
bar = .7 * voy["B"]["gates"]["edge"]
svg.line(x, Y(bar), x + w, Y(bar), dg.INK_SOFT, 1)
svg.text(x + 4, Y(bar) - 4, "70% of Voynich B: T570's refuted line", size=10)
last = med(t["gates"]["edge"] for t in SCRIBES[3][2]["B"])
dg.callout(svg, X(4) - 14, Y(last), f"{last / voy['B']['gates']['edge']:.1%} of Voynich B", dx=-44, dy=-34)
dg.better_hint(svg, x, y, w, h, "right", label="toward Voynich")
height = dg.footnote(svg, ["scripts/t570_ending_chart.py on T535's scribe", "Latin Bible, first 56,000 letters"], dg.host_specs(),
                     ["not a blind design: the rule was proposed after T566"], 460, "github.com/nmoinvaz/voynich-log")
(out / "t570.svg").write_text(svg.finish(height))
