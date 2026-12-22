"""T561 report and graph from t561.json. Usage: t561_report.py REPO BIBLES WORK DL OUTDIR (results/t561)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

out = Path(sys.argv[5]); R = json.load(open(out / "t561.json")); V = R["voynich"]
P46 = json.load(open(out.parent / "t546/t546.json"))["runs"]
P47 = json.load(open(out.parent / "t547/t547.json"))["runs"]
SEEDS, FIT, CS, best = range(760, 765), range(480, 483), (.95, .85, .7), R["chosen"]
new = {L: [R["runs"][f"verdict|{L}|{best}|{s}"] for s in SEEDS] for L in "BA"}
grid = {c: [R["runs"][f"grid|B|{c}|{s}"] for s in FIT] for c in CS}
soft0 = {L: [P46[f"verdict|half|{L}|0.95|0.1|{s}"] for s in range(680, 685)] for L in "BA"}
hard = {L: [P47[f"verdict|{L}|2|{s}"] for s in range(690, 695)] for L in "BA"}
med = lambda xs, f: statistics.median(f(x) for x in xs)
COLS = (("Reader", lambda y: y["recovered"], "{:.2%}"), ("Split share", lambda y: y["split"], "{:.1%}"),
        ("Singletons", lambda y: y["gates"]["single"], "{:.1%}"), ("Types per 10k", lambda y: y["t448"]["types"], "{:,.0f}"),
        ("Word-length CV", lambda y: y["t448"]["CV"], "{:.3f}"), ("Edge MI excess", lambda y: y["gates"]["edge"], "{:+.3f}"),
        ("R", lambda y: y["t448"]["R"], "{:.3f}"), ("Word-pair MI", lambda y: y["t448"]["wordmi"], "{:+.3f}"),
        ("T529 ratio", lambda y: y["t529"]["ratio"], "{:.2f}"), ("Regular-join share", lambda y: y["join"], "{:.1%}"),
        ("T448 missed", lambda y: len(y["misses"]), "{:g}"))
head = lambda first: ["", f"| {first} | " + " | ".join(c[0] for c in COLS) + " |", "|---|" + "---:|" * len(COLS)]


def cell(f, fm, xs):
    vals = [f(x) for x in xs]
    return "-" if None in vals else fm.format(statistics.median(vals))


row = lambda name, xs: f"| {name} | " + " | ".join(cell(f, fm, xs) for _, f, fm in COLS) + " |"
voy = lambda L: f"| Voynich {L} | " + " | ".join("-" if n in ("Reader", "T448 missed") else fm.format(f(V[L])) for n, f, fm in COLS) + " |"
md = ["## T561: the scribe usually lifts his pen after two half-units, but not always", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. T546's half-reading "
      "scribe (p_f .95, p_o .1); once a written word holds two half-units and the glyph habit would run on, he lifts anyway "
      "with chance c (a whole word counts 2). Plan: `plan.md`; controls: `controls.md`.", "",
      f"Verdict: **{R['verdict']}**. Eligible cells on B fit: {R['eligible'] or 'none'}; run on fresh seeds: c {best}.",
      "", "### Fit, B, seeds 480-482 (medians)", *head("c"), voy("B"), row("0 (T546, seeds 680-684)", soft0["B"])]
md += [row(str(c), grid[c]) for c in CS] + [row("T547 hard cap (blind base, 690-694)", hard["B"])]
for L in "BA":
    md += ["", f"### Section {L}, c {best}, seeds 760-764", *head("Text"), voy(L)]
    md += [row(f"Seed {s}", [x]) for s, x in zip(SEEDS, new[L])]
    md += [row("Median", new[L]), row("T546 median (c 0)", soft0[L]), row("T547 median", hard[L])]
GATES = (("Edge MI excess", "edge", "{:+.3f}"), ("Singletons", "single", "{:.1%}"), ("H1 chars", "h1c", "{:.3f}"),
         ("H1 glyphs", "h1g", "{:.3f}"), ("h2 chars", "h2c", "{:.3f}"), ("h2 glyphs", "h2g", "{:.3f}"), ("Tokens", "tokens", "{:,.0f}"))
keys = [g for g in GATES if g[1] in V["B"]["gates"]]
md += ["", "### `gates.py` measures (medians)", "", "| Text | " + " | ".join(g[0] for g in keys) + " |", "|---|" + "---:|" * len(keys)]
for L in "BA":
    for name, gs in ((f"Voynich {L}", [V[L]["gates"]]), (f"{L}, c {best}", [x["gates"] for x in new[L]])):
        md.append(f"| {name} | " + " | ".join(fm.format(med(gs, lambda g: g[k])) for _, k, fm in keys) + " |")
for L in "BA":
    md += ["", f"### T448 traits, section {L}", "", "| Trait | Voynich | " + " | ".join(map(str, SEEDS)) + " | Seeds matching |",
           "|---|---:|" + "---:|" * 6]
    for k in T448.KEYS:
        md.append(f"| {SC.LABEL[k]} | {SC.fmt(k, V[L]['t448'][k])} | " +
                  " | ".join(SC.fmt(k, x["t448"][k]) + ("" if k not in x["misses"] else " ✗") for x in new[L])
                  + f" | {sum(k not in x['misses'] for x in new[L])}/5 |")
md += ["", "### Half-units per written word (whole word = 2), medians", "",
       "| Text | Written words | 1 | 2 | 3 | 4 | 5 | 6+ | Forced after a part | Forced before a whole word | Pairs split |",
       "|---|" + "---:|" * 10]


def halves(name, xs):
    def share(x, lo, hi):
        h = x["pen"]["half units"]
        return sum(v for k, v in h.items() if lo <= int(k) <= hi) / x["pen"]["tokens"]
    cells = [f"{med(xs, lambda x: x['pen']['tokens']):,.0f}"]
    cells += [f"{med(xs, lambda x: share(x, n, n if n < 6 else 999)):.1%}" for n in range(1, 7)]
    cells += [f"{med(xs, lambda x: x['pen'].get(k, 0)):,.0f}" for k in ("forced", "forced before a whole word", "pair split")]
    md.append(f"| {name} | " + " | ".join(cells) + " |")


for L in "BA":
    halves(f"{L}, c {best}", new[L])
    halves(f"{L}, T547", hard[L])
for c in CS:
    halves(f"B fit, c {c}", grid[c])
md += ["", "## Verdict", "", "| Check | B | B passes | A | A passes |", "|---|---:|---|---:|---|"]
for name, k, ok, fm in (("Types per 10k within 10%", "types", "types_ok", "{:,.0f}"), ("Word-length CV in band", "cv", "cv_ok", "{:.3f}"),
                        ("Split share within 25%", "split", "split_ok", "{:.1%}"), ("Singletons within 10%", "single", "single_ok", "{:.1%}"),
                        ("Median misses (B <= 2, A <= 3)", "misses", "misses_ok", "{:g}")):
    md.append(f"| {name} | " + " | ".join(f"{fm.format(R['checks'][L][k])} | {'yes' if R['checks'][L][ok] else 'no'}" for L in "BA") + " |")
md += ["", f"Lowest recovery over the ten verdict texts: {min(x['recovered'] for L in 'BA' for x in new[L]):.2%}. Grid c with "
       f"singletons within 10% and CV in band on B fit: {R['both_on_fit'] or 'none'}. Verdict: **{R['verdict']}**.", "",
       "Graph: `t561.svg` (`scripts/t561_report.py`)."]
note = out / "reading.md"
if note.exists(): md += ["", note.read_text().rstrip()]
(out / "t561.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

PX, W, PH = 80, 540, 200
svg = dg.Svg(760)
y0 = dg.caption(svg, 16, 24, "A soft stop after two half-units", "chance c of lifting at a full word; c 0 is T546, c 1 a hard stop")
dg.legend(svg, 744, 24, [("B", dg.SERIES[0]), ("A", dg.SERIES[1])])
PANELS = (("Singletons among word types (%)", lambda y: y["gates"]["single"], (.45, .8), "{:.0%}"),
          ("Word-length CV (signs)", lambda y: y["t448"]["CV"], (.30, .55), "{:.2f}"))
for p, (label, f, lim, fm) in enumerate(PANELS):
    top = y0 + 10 + p * (PH + 70)
    X, Y = dg.axes(svg, PX, top, W, PH, (-.05, 1.08), lim, "chance c of lifting once the word holds two half-units", label,
                   xfmt=lambda v: f"{v:g}", yfmt=lambda v, fm=fm: fm.format(v))
    for L, col, dy in (("B", dg.SERIES[0], 4), ("A", dg.SERIES[1], -3)):
        target = f(V[L])
        svg.line(PX, Y(target), PX + W, Y(target), col, 1.2)
        svg.text(PX + W + 4, Y(target) + dy + (5 if p == 0 and L == "B" else 0), f"Voynich {L} {fm.format(target)}", size=10)
    pts = [(0, soft0["B"])] + [(c, grid[c]) for c in sorted(CS)]
    for (c1, a), (c2, b) in zip(pts, pts[1:]):
        svg.line(X(c1), Y(med(a, f)), X(c2), Y(med(b, f)), dg.GRID, 2)
    for c, xs in pts[1:]:
        dg.marker(svg, "diamond", X(c), Y(med(xs, f)), dg.SERIES[0], f"B fit median, c {c}: {fm.format(med(xs, f))}")
    for c, d, tag, shape in ((0, soft0, "T546", "square"), (best, new, f"c {best} fresh", "circle"), (1.0, hard, "T547", "triangle")):
        for L, col, shift in (("B", dg.SERIES[0], -.008), ("A", dg.SERIES[1], .008)):
            for y in d[L]:
                dg.marker(svg, shape, X(c + shift), Y(f(y)), col, f"{tag}, {L}: {fm.format(f(y))}")
    low = p == 0
    dg.callout(svg, X(0), Y(med(soft0["B"], f)), "T546", dx=30, dy=32 if low else -30)
    dg.callout(svg, X(1.0), Y(med(hard["B"], f)), "T547 (blind base)", dx=-60, dy=30 if low else 36)
    dg.callout(svg, X(best), Y(med(new["B"], f)), f"c {best}, fresh seeds", dx=-60, dy=-34 if low else 56)
height = dg.footnote(svg, ["scripts/t561_soft_cap.py; results/t546, t547", "diamonds: B fit 480-482",
                           "Latin Bible, first 56,000 letters", "seeds 680-684, 760-764, 690-694"], dg.host_specs(),
                     ["not a blind design: the soft cap was proposed after T546 and T547 were seen"], y0 + 10 + 2 * PH + 70 + 40,
                     "github.com/nmoinvaz/voynich-log")
(out / "t561.svg").write_text(svg.finish(height))
