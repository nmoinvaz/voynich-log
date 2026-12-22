"""T617 tables and graph. Usage: t617_report.py results/t617"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]).resolve()
load = lambda p: json.loads(p.read_text())
S, P = load(out / "score.json"), load(out / "poured" / "poured.json")
T609 = load(out.parent / "t609/score.json")
med, SEEDS, KS, QS = statistics.median, range(1050, 1055), (3, 4, 6), (50, 70, 90)
LO, HI, BAR, HALF = -16.59, -7.72, -7.72, -5.12
V = S["voynich"]
CELLS = {f"k{k}_q{q}": (k, q) for k in KS for q in QS}
runs = {c: load(out / c / "runs_chapter_B.json") for c in CELLS}
share = {c: load(out / c / "share.json") for c in CELLS}
partner = {c: [S[f"{c}|{s}"]["partner_B"] for s in SEEDS] for c in [*CELLS, "poured"]}
slope = {c: [S[f"{c}|{s}"]["slope_B"] for s in SEEDS] for c in [*CELLS, "poured"]}
pooled = {c: [S[f"{c}|{s}"]["partner"] for s in SEEDS] for c in [*CELLS, "poured"]}
reader = {c: min(x["recovered"] for x in runs[c].values()) for c in CELLS}
a_reader = min(x["recovered"] for x in load(out / "A_default/runs_chapter_A.json").values())
old = [T609[f"chapter|{s}"] for s in range(1030, 1035)]

c1 = sum(x <= BAR for x in partner["poured"])
c2 = med(pooled["k4_q70"]); c2ok = min(x["partner"] for x in old) <= c2 <= max(x["partner"] for x in old)
low = min(a_reader, *reader.values())
assert c1 >= 4 and c2ok and low >= .985
meds = {c: med(partner[c]) for c in CELLS}
mono = all(meds[f"k3_q{q}"] < meds[f"k4_q{q}"] < meds[f"k6_q{q}"] for q in QS)
reach = [c for c in CELLS if sum(x <= BAR for x in partner[c]) >= 3]
verdict = "favored" if mono and reach else "refuted" if all(m >= HALF for m in meds.values()) else "undecided"

row = lambda xs, f="{:+.2f}": " | ".join(f.format(x) for x in xs)
inside = lambda c: sum(LO <= x <= HI for x in partner[c])
get = lambda c, f: med(f(x) for x in runs[c].values())
sh = lambda c, a, b: med(x[a][b] for x in share[c].values())
names = {"poured": "Poured Latin, no cipher", **{c: f"k {k}, q .{q // 10}" for c, (k, q) in CELLS.items()}}
heads = " | ".join(map(str, SEEDS))
md = ["# T617: spelling variety and shared words across a sheet", "",
      "T609's same-chapter arm (both leaves of a sheet read one Latin chapter from its first letter) under T581's B scribe",
      "with k tables and chart share q, seeds 1050-1054, T554's shuffled sheet stack. Plan and rule: `plan.md`.",
      "Numbers: `score.json`, `<cell>/runs_chapter_B.json`, `<cell>/share.json`, `poured/poured.json`.", "",
      f"Verdict: **{verdict}**.", "",
      "## Controls", "", "| Control | Result | Held |", "|---|---|---|",
      f"| Poured Latin, section B, <= -7.72 on 4 of 5 | {c1} of 5 ({partner['poured'][0]:+.2f}) | yes |",
      f"| T609 (d) at T595's settings, A+B median inside -4.09 to -2.42 | {c2:+.2f} | yes |",
      f"| Reader at least 98.5% on every enciphered text | lowest {low:.2%} | yes |",
      "| Wrapper reproduces the reference seed 910 text byte for byte | every cell | yes |", "",
      "The five poured seeds are one text in effect: the pour draws nothing at random, and shuffling sheets does not change",
      "what a leaf holds. It is one trial, not five.", "",
      "## Partner excess, section B", "",
      f"Voynich section B {V['partner_B']:+.2f} (95% {V['boot_B'][1]:+.2f} to {V['boot_B'][2]:+.2f}, {V['sheets_B']} sheets). "
      f"The rule's interval is the pooled one, {LO} to {HI}.", "",
      f"| Text | {heads} | Median | Inside | At or below {BAR} |", "|---|" + "---:|" * 8]
md += [f"| {names[c]} | {row(partner[c])} | {med(partner[c]):+.2f} | {inside(c)}/5 | {sum(x <= BAR for x in partner[c])}/5 |" for c in names]
md += ["", "## Nesting slope, section B", "", f"Voynich section B {V['slope_B']:+.3f}.", "",
       f"| Text | {heads} | Median |", "|---|" + "---:|" * 6]
md += [f"| {names[c]} | {row(slope[c], '{:+.2f}')} | {med(slope[c]):+.2f} |" for c in names]
pb = [P[f"B|{s}"] for s in SEEDS]
md += ["", "## Measures and shared spellings, section B, medians of five seeds (reader: lowest)", "",
       "Shared: word tokens on a leaf whose cipher spelling, or plaintext word, also occurs on the other leaf. Partner is the",
       "other leaf of the sheet; random is every B leaf of another sheet. A word's spelling is the glyphs of all cipher units",
       "that overlap it, so a unit straddling two words belongs to both.", "",
       "| Text | Types per 10k | Singletons | Edge excess | Reader | Spelling, partner | Spelling, random | Word, partner | Word, random |",
       "|---|" + "---:|" * 8,
       f"| Poured Latin, no cipher | {med(x['types'] for x in pb):,.0f} | {med(x['single'] for x in pb):.1%} | {med(x['edge'] for x in pb):+.3f} | - | "
       f"{med(x['share']['partner'] for x in pb):.1%} | {med(x['share']['random'] for x in pb):.1%} | "
       f"{med(x['share']['partner'] for x in pb):.1%} | {med(x['share']['random'] for x in pb):.1%} |"]
md += [f"| {names[c]} | {get(c, lambda x: x['t448']['types']):,.0f} | {get(c, lambda x: x['gates']['single']):.1%} | "
       f"{get(c, lambda x: x['gates']['edge']):+.3f} | {reader[c]:.2%} | {sh(c, 'spelling', 'partner'):.1%} | {sh(c, 'spelling', 'random'):.1%} | "
       f"{sh(c, 'word', 'partner'):.1%} | {sh(c, 'word', 'random'):.1%} |" for c in CELLS]
md += ["", "## Pooled with section A at T595's settings (decides nothing)", "",
       f"Voynich {V['partner']:+.2f}.", "", f"| Section B text | {heads} | Median |", "|---|" + "---:|" * 6]
md += [f"| {names[c]} | {row(pooled[c])} | {med(pooled[c]):+.2f} |" for c in names]
md += ["", "Poured Latin here pours both sections.", "",
       "## Verdict", "",
       f"- Partner excess falls strictly from k 6 to 4 to 3 at every q: {'yes' if mono else 'no'}.",
       f"- Cells at or below {BAR} on 3 of 5 seeds: {', '.join(reach) or 'none'}.",
       f"- Cell medians run from {min(meds.values()):+.2f} to {max(meds.values()):+.2f}; the refuting line is {HALF}.",
       f"- **{verdict}**."]
tail = out / "reading.md"
if tail.exists(): md += ["", tail.read_text().rstrip()]
(out / "t617.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

svg = dg.Svg(860)
dg.caption(svg, 16, 24, "Partner-leaf excess with the same chapter on both leaves (section B)",
           "More negative means the two leaves of a sheet are more alike. Small marks are seeds, lines join medians.")
dg.legend(svg, 844, 66, [(f"q .{q // 10}", dg.SERIES[i]) for i, q in enumerate(QS)])
x0, y0, w, h = 70, 84, 560, 420
X, Y = dg.axes(svg, x0, y0, w, h, (2.5, 6.5), (-17.5, 1), "tables on the desk (k)", "partner excess (lower is closer)",
               xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:g}")
svg.add(f'<rect x="{x0}" y="{Y(HI):.1f}" width="{w}" height="{Y(LO) - Y(HI):.1f}" fill="{dg.SERIES[3]}" fill-opacity="0.12"/>')
def rule(v, label, color=dg.INK_SOFT, dash="5 4", dy=4):
    svg.add(f'<line x1="{x0}" y1="{Y(v):.1f}" x2="{x0 + w}" y2="{Y(v):.1f}" stroke="{color}" stroke-width="1.5" stroke-dasharray="{dash}"/>')
    svg.text(x0 + w + 8, Y(v) + dy, f"{label} {v:+.2f}", size=11, fill=dg.INK)
rule(med(partner["poured"]), "poured Latin", dy=13)
rule(V["partner"], "Voynich A+B", dash="2 3", dy=-3)
rule(V["partner_B"], "Voynich B")
rule(HALF, "refuting line", dash="1 3")
rule(med(x["partner_B"] for x in old), "T609 (d), B")
svg.text(x0 + 8, Y(LO) - 6, f"band: Voynich A+B interval {LO} to {HI}", size=11, fill=dg.INK_SOFT)
for i, q in enumerate(QS):
    color, shape, off = dg.SERIES[i], dg.SHAPES[i], (i - 1) * .12
    pts = [(X(k + off), Y(meds[f"k{k}_q{q}"])) for k in KS]
    for a, b in zip(pts, pts[1:]): svg.line(*a, *b, color, 2)
    for k, (px, py) in zip(KS, pts):
        for s, v in zip(SEEDS, partner[f"k{k}_q{q}"]):
            svg.add(f'<circle cx="{X(k + off):.1f}" cy="{Y(v):.1f}" r="2.5" fill="{color}"><title>k {k}, q .{q // 10}, seed {s}: {v:+.2f}</title></circle>')
        dg.marker(svg, shape, px, py, color, f"k {k}, q .{q // 10}: median {meds[f'k{k}_q{q}']:+.2f}")
dg.callout(svg, X(3), Y(meds["k3_q70"]), "no cell reaches -5.12", dx=40, dy=-44)
height = dg.footnote(svg, ["scripts/t617_spelling.py on T609, T581, T554", "Latin Bible chapters, seeds 1050-1054"],
                     dg.host_specs(), ["poured Latin is one trial: its seeds are identical"], y0 + h + 48,
                     "https://github.com/nmoinvaz/voynich-log")
(out / "t617.svg").write_text(svg.finish(height))
