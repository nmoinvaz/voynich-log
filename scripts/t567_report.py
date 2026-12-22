"""T567 report and graph from t567.json. Usage: t567_report.py OUTDIR (results/t567)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import INK, INK_SOFT, SERIES, Svg, axes, better_arrow, caption, callout, footnote, host_specs, marker  # noqa: E402

out = Path(sys.argv[1]); rd = out.parent
R = json.loads((out / "t567.json").read_text()); V, VS = R["voynich"], R["voynich sheet"]
OLD = json.loads((rd / "t554/t554.json").read_text())
VCI, SEEDS, KEYS, med = (-16.59, -7.72), range(820, 825), list(V["B"]["t448"]), statistics.median
run = lambda L, s: R["runs"][f"{L}|{s}"]
inside = lambda x: VCI[0] <= x <= VCI[1]
rows = [[x.strip() for x in ln.strip("|").split("|")] for ln in (rd / "t303.md").read_text().splitlines()]
series = [("T535: five words", {s: OLD["books"][f"t535|{s}"]["partner"] for s in range(610, 615)}),
          ("T554: per-sheet tables", {s: OLD["books"][f"sheet|{s}"]["partner"] for s in range(740, 745)}),
          ("T303: loose-sheet copyist", {int(r[2]): float(r[3]) for r in rows if len(r) == 5 and r[1] == "sheets as units, shuffled"}),
          ("T567: whole-sheet memory", {s: R["books"][str(s)]["partner"] for s in SEEDS})]

md = ["## T567: the card habit looks over the whole open sheet", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. Plan: `plan.md`; controls: `controls.md`.",
      "", "### Sheet map (d2 x 1000, one book = A plus B per seed)", "",
      "| Text | Seed | Partner excess | inside -16.59 to -7.72 | Nesting slope | Partner A / B |", "|---|---:|---:|---|---:|---:|",
      f"| Voynich | - | {VS['partner']:+.2f} | yes | {VS['slope']:+.3f} | {VS['partner_A']:+.2f} / {VS['partner_B']:+.2f} |"]
for s in SEEDS:
    x = R["books"][str(s)]
    md.append(f"| T567 | {s} | {x['partner']:+.2f} | {'yes' if inside(x['partner']) else 'no'} | {x['slope']:+.3f} | {x['partner_A']:+.2f} / {x['partner_B']:+.2f} |")
mx = lambda k: med(R["books"][str(s)][k] for s in SEEDS)
md.append(f"| **T567** | median | {mx('partner'):+.2f} | {R['rule']['partner inside, seeds']}/5 | {mx('slope'):+.3f} | {mx('partner_A'):+.2f} / {mx('partner_B'):+.2f} |")
md += ["", "| Partner excess, median of five seeds | Value |", "|---|---:|", f"| Voynich | {VS['partner']:+.2f} |",
       *(f"| {n} | {med(d.values()):+.2f} |" for n, d in series)]


def row(name, seed, x):
    g, t, miss = x["gates"], x["t448"], x.get("misses")
    return (f"| {name} | {seed} | " + (f"{x['recovered']:.2%}" if "recovered" in x else "-") +
            f" | {t['drift'][0]:+.3f} (p {t['drift'][1]:.3f}) | {g['edge']:+.3f} | {g['single']:.1%} | {g['h2c']:.3f} / {g['h2g']:.3f} | "
            f"{t['types']:,.0f} | " + ("- |" if miss is None else f"{len(miss)}: {', '.join(miss)} |"))


for L in "BA":
    md += ["", f"### Section {L}: reader, drift, gates and misses", "",
           "| Text | Seed | Reader | Drift rho | Edge excess (gates) | Singletons | h2 chars / glyphs | Types per 10k | T448 missed |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---|", row(f"Voynich {L}", "-", V[L]), *(row("T567", s, run(L, s)) for s in SEEDS)]
    xs = [run(L, s) for s in SEEDS]
    g = lambda k: med(x["gates"][k] for x in xs)
    md.append(f"| **T567** | median | {med(x['recovered'] for x in xs):.2%} | {med(x['t448']['drift'][0] for x in xs):+.3f} | {g('edge'):+.3f} | "
              f"{g('single'):.1%} | {g('h2c'):.3f} / {g('h2g'):.3f} | {med(x['t448']['types'] for x in xs):,.0f} | {med(len(x['misses']) for x in xs):g} |")
fmt = lambda k, v: f"{v[0]:+.3f}" if k == "drift" else f"{v:,.0f}" if k == "types" else f"{v:+.3f}"
for L in "BA":
    md += ["", f"### Section {L}: the 12 T448 traits (x marks a miss)", "",
           "| Text | Seed | " + " | ".join(KEYS) + " |", "|---|---:|" + "---:|" * len(KEYS),
           f"| Voynich {L} | - | " + " | ".join(fmt(k, V[L]["t448"][k]) for k in KEYS) + " |"]
    md += [f"| T567 | {s} | " + " | ".join(fmt(k, run(L, s)["t448"][k]) + (" x" if k in run(L, s)["misses"] else "") for k in KEYS) + " |" for s in SEEDS]
    md.append("| **T567** | median | " + " | ".join(fmt(k, [med(run(L, s)["t448"][k][0] for s in SEEDS)] if k == "drift"
              else med(run(L, s)["t448"][k] for s in SEEDS)) for k in KEYS) + " |")
r = R["rule"]
md += ["", "## Verdict", "",
       f"- Partner excess inside the Voynich interval: {r['partner inside, seeds']}/5 seeds (favored needs 3, refuted at 1 or fewer).",
       f"- Nesting slope below +6.47: {r['slope below nesting, seeds']}/5 seeds (needs 5).",
       f"- Drift matches: A {r['drift matches']['A']}/5, B {r['drift matches']['B']}/5 (needs 3).",
       f"- Median misses: B {r['median misses']['B']:g} (at most 1), A {r['median misses']['A']:g} (at most 2).",
       f"- Lowest recovery over the ten texts: {min(run(L, s)['recovered'] for L in 'AB' for s in SEEDS):.2%}.",
       f"- Verdict: **{R['verdict']}**"]
(out / "t567.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

svg = Svg(900)
top = caption(svg, 16, 22, "Partner-leaf excess: how alike the two leaves of one sheet are",
              "Further left is more alike than their binding distance predicts. One marker per seed; the tick is the median.")
x0, y0, pw, ph = 210, top + 16, 650, 240
items = [("Voynich", {"all": VS["partner"]})] + series
allx = [v for _, d in items for v in d.values()] + list(VCI)
xr = (min(-18, min(allx) - 1.5), max(3, max(allx) + 1.5))
sign = lambda v: f"{v:+.0f}" if v else "0"
xm, ym = axes(svg, x0, y0, pw, ph, xr, (0, len(items)), "partner-leaf excess (d2 x 1000), lower is more alike", "model",
              xfmt=sign, yfmt=lambda v: "")
for e in VCI: svg.line(xm(e), y0, xm(e), y0 + ph, SERIES[0])
svg.line(xm(0), y0, xm(0), y0 + ph, INK_SOFT)
for i, (name, d) in enumerate(items):
    y = ym(len(items) - i - .5); color = SERIES[[0, 3, 6, 2, 1][i]]
    svg.text(x0 - 30, y + 4, name, size=11, fill=INK, anchor="end")
    if i: svg.line(xm(med(d.values())), y - 11, xm(med(d.values())), y + 11, INK, 2)
    for k, (s, v) in enumerate(sorted(d.items(), key=lambda t: t[1])):
        marker(svg, "diamond" if not i else "circle", xm(v), y + ((k % 3) - 1) * (7 if i else 0), color, f"{name}, seed {s}: {v:+.2f}")
callout(svg, xm(VS["partner"]), ym(len(items) - .5), f"Voynich {VS['partner']:+.2f}, lines: 95% interval", dx=70, dy=2)
y = ym(.5)
callout(svg, xm(med(series[-1][1].values())), y, f"T567 median {med(series[-1][1].values()):+.2f}", dx=-110, dy=-2)
better_arrow(svg, x0 + pw - 20, y0 - 8, x0 + pw - 150, y0 - 8, label="partners alike")
height = footnote(svg, ["Voynich: ZL3b-n.txt", "t303_sheet_map.py (seeds 21-25)", "t535_combined_edge.py (610-614)",
                        "t554_sheet_revisions.py (740-744)", "t567_sheet_memory.py (820-824)"], host_specs(), [], y0 + ph + 50)
(out / "t567.svg").write_text(svg.finish(height))
