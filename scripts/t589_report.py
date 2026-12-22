"""T589 report and graph from t589.json. Usage: t589_report.py OUTDIR (results/t589)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, INK_SOFT, SERIES, Svg, axes, better_hint, callout, caption, footnote, host_specs,  # noqa: E402
                         legend, marker)

out = Path(sys.argv[1]); rd = out.parent
R = json.loads((out / "t589.json").read_text()); V, VS = R["voynich"], R["voynich sheet"]
P = json.loads((rd / "t577/t577.json").read_text())
med, VCI, chosen = statistics.median, (-16.59, -7.72), R["chosen"]
S, SEEDS, OLD, KEYS = (.1, .25, .5), range(943, 948), range(870, 875), list(V["B"]["t448"])
ref = R["same_twice_reference"]
VOY_TWICE = {"A": .94, "B": .89}  # T549's logged values for the Voynich
run = lambda s, L, i: R["runs"][f"{s:g}|{L}|{i}"]
book = lambda s, i: R["books"][f"{s:g}|{i}"]
inside = lambda x: VCI[0] <= x <= VCI[1]

# one arm: label, per-seed books, per-section per-seed run records, same-word-twice values
ARMS = [("T577 no copying", [P["books"][f"c000w|{i}"] for i in OLD], {L: [P["runs"][f"c000w|{L}|{i}"] for i in OLD] for L in "AB"},
         {L: [ref[f"c000w|{L}|{i}"] for i in OLD] for L in "AB"}),
        ("T577 c 1.0 (s 0)", [P["books"][f"c100|{i}"] for i in OLD], {L: [P["runs"][f"c100|{L}|{i}"] for i in OLD] for L in "AB"},
         {L: [ref[f"c100|{L}|{i}"] for i in OLD] for L in "AB"})]
ARMS += [(f"s {s:g}" + (" (chosen)" if s == chosen else ""), [book(s, i) for i in SEEDS], {L: [run(s, L, i) for i in SEEDS] for L in "AB"},
          {L: [run(s, L, i)["same_twice"] for i in SEEDS] for L in "AB"}) for s in S]

md = ["## T589: he copies the sheet's cipher word, but his pen slips now and then", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. Plan: `plan.md`; controls: `controls.md`.",
      f"Chosen s on B seeds 940-942: **{chosen:g}**. Verdict seeds 943-947. T577 rows are its seeds 870-874.",
      "A slip takes another column of the current quire's six for the same letter (one column alone holds only one spelling); see `plan.md`.",
      f"Lowest reader over all T589 texts: {min(x['recovered'] for x in R['runs'].values()):.2%}. Slipped spellings the reader takes for another letter: "
      f"{sum(x['misread'] for x in R['runs'].values())}. Slips with no other spelling: {sum(x['failed'] for x in R['runs'].values())}.", "",
      "### Fit on B, seeds 940-942", "", "| s | Median T448 misses | Total misses | Lowest reader | Eligible |", "|---:|---:|---:|---:|---|",
      *(f"| {s} | {x['median misses']:g} | {x['total misses']} | {x['lowest reader']:.2%} | {'yes' if x['eligible'] else 'no'} |" for s, x in R["fit"].items()),
      "", "### Sheet map (d2 x 1000, one book = A plus B per seed)", "",
      "| Text | Seed | Partner excess | inside -16.59 to -7.72 | Nesting slope | Partner A / B |", "|---|---:|---:|---|---:|---:|",
      f"| Voynich | - | {VS['partner']:+.2f} | yes | {VS['slope']:+.3f} | {VS['partner_A']:+.2f} / {VS['partner_B']:+.2f} |"]
for name, books, *_ in ARMS:
    if name.startswith("s "):
        md += [f"| {name} | {i} | {x['partner']:+.2f} | {'yes' if inside(x['partner']) else 'no'} | {x['slope']:+.3f} | "
               f"{x['partner_A']:+.2f} / {x['partner_B']:+.2f} |" for i, x in zip(SEEDS, books)]
    m = lambda k: med(x[k] for x in books)
    md.append(f"| **{name}** | median | {m('partner'):+.2f} | {sum(inside(x['partner']) for x in books)}/5 | {m('slope'):+.3f} | "
              f"{m('partner_A'):+.2f} / {m('partner_B'):+.2f} |")


def cells(x, twice):
    g, t = x["gates"], x["t448"]
    pc = lambda k: f"{x[k]:.1%}" if k in x else "-"
    return [pc("recovered"), pc("copied_words"), pc("slipped_share"), f"{t['wordmi']:+.3f}", f"{g['edge']:+.3f}", f"{x['near']:+.1%}",
            f"{g['single']:.1%}", f"{t['types']:,.0f}", f"{g['h2c']:.3f} / {g['h2g']:.3f}", f"{twice:.2f}"]


def middle(xs, twice):
    g = lambda k: med(x["gates"][k] for x in xs)
    pc = lambda k: f"{med(x[k] for x in xs):.1%}" if k in xs[0] else "-"
    return [pc("recovered"), pc("copied_words"), pc("slipped_share"), f"{med(x['t448']['wordmi'] for x in xs):+.3f}", f"{g('edge'):+.3f}",
            f"{med(x['near'] for x in xs):+.1%}", f"{g('single'):.1%}", f"{med(x['t448']['types'] for x in xs):,.0f}",
            f"{g('h2c'):.3f} / {g('h2g'):.3f}", f"{med(twice):.2f}"]


HEAD = ["Reader", "Words copied", "Copies slipped", "Word-pair MI", "Edge excess", "Near-repeat excess", "Singletons", "Types per 10k",
        "h2 chars / glyphs", "Same word twice O/E"]
table = lambda first: [f"| {' | '.join(first + HEAD)} | T448 misses |", "|" + "---|" * len(first) + "---:|" * len(HEAD) + "---:|"]
for L in "BA":
    g, t = V[L]["gates"], V[L]["t448"]
    voy = ["-", "-", "-", f"{t['wordmi']:+.3f}", f"{g['edge']:+.3f}", f"{V[L]['near']:+.1%}", f"{g['single']:.1%}", f"{t['types']:,.0f}",
           f"{g['h2c']:.3f} / {g['h2g']:.3f}", f"{VOY_TWICE[L]:.2f}"]
    md += ["", f"### Section {L}, medians of five seeds", "", *table(["Text"]), f"| Voynich {L} | " + " | ".join(voy) + " | - |"]
    md += [f"| {name} | " + " | ".join(middle(runs[L], twice[L])) + f" | {med(len(x['misses']) for x in runs[L]):g} |"
           for name, _, runs, twice in ARMS]
for L in "BA":
    md += ["", f"### Section {L}, per verdict seed", "", *table(["s", "Seed"])[:2]]
    md[-2] = md[-2].replace("T448 misses", "T448 missed")
    md += [f"| {s} | {i} | " + " | ".join(cells(run(s, L, i), run(s, L, i)["same_twice"])) +
           f" | {len(run(s, L, i)['misses'])}: {', '.join(run(s, L, i)['misses'])} |" for s in S for i in SEEDS]
fmt = lambda k, v: f"{v[0]:+.3f}" if k == "drift" else f"{v:,.0f}" if k == "types" else f"{v:+.3f}"
for L in "BA":
    md += ["", f"### Section {L}: the 12 T448 traits, medians (number of seeds missing each in brackets)", "",
           "| Text | " + " | ".join(KEYS) + " |", "|---|" + "---:|" * len(KEYS), f"| Voynich {L} | " + " | ".join(fmt(k, V[L]["t448"][k]) for k in KEYS) + " |"]
    for name, _, runs, _ in ARMS:
        xs = runs[L]
        md.append(f"| {name} | " + " | ".join(fmt(k, [med(x["t448"][k][0] for x in xs)] if k == "drift" else med(x["t448"][k] for x in xs))
                  + (f" ({n})" if (n := sum(k in x["misses"] for x in xs)) else "") for k in KEYS) + " |")
r = R["rule"]
md += ["", f"## Verdict (chosen s {chosen:g})", "",
       f"- Partner excess inside the Voynich interval: {r['partner inside, seeds']}/5 seeds (favored needs 3).",
       *(f"- {L}: median near-repeat excess {r['near median'][L]:+.1%} against {V[L]['near']:+.1%}: "
         f"{'within' if r['near within 25%'][L] else 'outside'} 25%." for L in "AB"),
       f"- Word-pair MI in band: A {r['wordmi in band, seeds']['A']}/5, B {r['wordmi in band, seeds']['B']}/5 seeds (needs 3).",
       "- Median partner excess by s: " + ", ".join(f"{s}: {v:+.2f}" for s, v in r["partner median by s"].items())
       + f" (refuted if none is below T577's {r['T577 partner median']:+.2f}).",
       f"- Other texts flagged: {', '.join(R['flagged']) or 'none'}.",
       f"- Verdict: **{R['verdict']}**"]
(out / "t589.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

XS = (0, *S)
books = {0: [P["books"][f"c100|{i}"] for i in OLD], **{s: [book(s, i) for i in SEEDS] for s in S}}
mi = {L: {0: [P["runs"][f"c100|{L}|{i}"]["t448"]["wordmi"] for i in OLD], **{s: [run(s, L, i)["t448"]["wordmi"] for i in SEEDS] for s in S}} for L in "AB"}
none = {"p": med(P["books"][f"c000w|{i}"]["partner"] for i in OLD),
        **{L: med(P["runs"][f"c000w|{L}|{i}"]["t448"]["wordmi"] for i in OLD) for L in "AB"}}
svg = Svg(900)
x0, pw, ph = 80, 590, 270
sx = lambda v: f"{v:g}"


def ref_line(ym, v, text, color, dy=4):
    svg.add(f'<line x1="{x0}" y1="{ym(v):.1f}" x2="{x0 + pw}" y2="{ym(v):.1f}" stroke="{color}" stroke-width="1.5" stroke-dasharray="5 4"/>')
    svg.text(x0 + pw + 8, ym(v) + dy, text, size=11, fill=INK)


def series(xm, ym, data, color, shape, shift, what):
    for a, b in zip(XS, XS[1:]):
        svg.line(xm(a) + shift, ym(med(data[a])), xm(b) + shift, ym(med(data[b])), color, 2)
    for s in XS:
        svg.line(xm(s) + shift, ym(min(data[s])), xm(s) + shift, ym(max(data[s])), color, 1)
        marker(svg, shape, xm(s) + shift, ym(med(data[s])), color, f"{what}, s {s:g}: median {med(data[s]):+.3f}, range {min(data[s]):+.3f} to {max(data[s]):+.3f}")


top = caption(svg, 16, 22, "Partner-leaf excess against the chance of a slip", "Median of five seeds, bar from lowest to highest. Lower is more alike.")
allp = [x["partner"] for b in books.values() for x in b] + list(VCI)
xm, ym = axes(svg, x0, top, pw, ph, (-.04, .54), (min(-18, min(allp) - 1), max(2, max(allp) + 1)), "chance s that a copied cipher word slips",
              "partner excess (d2 x 1000)", xfmt=sx, yfmt=lambda v: f"{v:g}")
for e in VCI: svg.line(x0, ym(e), x0 + pw, ym(e), SERIES[2], 1)
ref_line(ym, VS["partner"], f"Voynich {VS['partner']:+.2f}", SERIES[2])
svg.text(x0 + pw + 8, ym(VS["partner"]) + 20, "solid lines: 95% interval", size=10)
ref_line(ym, none["p"], f"no copying {none['p']:+.2f}", SERIES[9])
series(xm, ym, {s: [x["partner"] for x in books[s]] for s in XS}, SERIES[1], "circle", 0, "partner excess")
callout(svg, xm(0), ym(med(x["partner"] for x in books[0])), f"T577 c 1.0 {med(x['partner'] for x in books[0]):+.2f}", dx=30, dy=-26)
better_hint(svg, x0, top + 60, pw, ph - 60, "inside", label="more alike", reverse=True)

y2 = top + ph + 66
top2 = caption(svg, 16, y2, "Word-pair MI against the chance of a slip", "Median of five seeds, bar from lowest to highest, in bits. Dashed: reference values.")
legend(svg, x0 + pw, y2 + 30, [("section A", SERIES[0]), ("section B", SERIES[1])])
allm = [v for d in mi.values() for vs in d.values() for v in vs]
xm, ym = axes(svg, x0, top2, pw, ph, (-.04, .54), (0, max(allm) * 1.1), "chance s that a copied cipher word slips", "word-pair MI (bits)",
              xfmt=sx, yfmt=lambda v: f"{v:.2f}")
ref_line(ym, V["A"]["t448"]["wordmi"], f"Voynich A {V['A']['t448']['wordmi']:.3f}", SERIES[0], 8)
ref_line(ym, V["B"]["t448"]["wordmi"], f"Voynich B {V['B']['t448']['wordmi']:.3f}", SERIES[1], 0)
ref_line(ym, none["A"], f"no copying A {none['A']:.3f}", SERIES[0])
ref_line(ym, none["B"], f"no copying B {none['B']:.3f}", SERIES[1])
series(xm, ym, mi["A"], SERIES[0], "circle", -4, "word-pair MI, A")
series(xm, ym, mi["B"], SERIES[1], "square", 4, "word-pair MI, B")
callout(svg, xm(0) + 4, ym(med(mi["B"][0])), "T577 c 1.0", dx=30, dy=-18)
height = footnote(svg, ["Voynich: ZL3b-n.txt", "s 0: t577_sheet_copy.py (870-874)", "s > 0: t589_slip.py (943-947)"], host_specs(), [], top2 + ph + 56)
(out / "t589.svg").write_text(svg.finish(height))
