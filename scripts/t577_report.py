"""T577 report and graph from t577.json. Usage: t577_report.py OUTDIR (results/t577)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import INK, INK_SOFT, SERIES, Svg, axes, better_arrow, caption, callout, footnote, host_specs, marker  # noqa: E402

out = Path(sys.argv[1]); rd = out.parent
R = json.loads((out / "t577.json").read_text()); V, VS = R["voynich"], R["voynich sheet"]
T554, T567 = (json.loads((rd / f"{t}/{t}.json").read_text())["books"] for t in ("t554", "t567"))
VCI, SEEDS, KEYS, med = (-16.59, -7.72), range(870, 875), list(V["B"]["t448"]), statistics.median
NAMES = {"c100": "T577 c 1.0", "c050": "T577 c .5", "c000w": "baseline c 0, word-bounded"}
run = lambda a, L, s: R["runs"][f"{a}|{L}|{s}"]
book = lambda a, s: R["books"][f"{a}|{s}"]
inside = lambda x: VCI[0] <= x <= VCI[1]
rows = [[x.strip() for x in ln.strip("|").split("|")] for ln in (rd / "t303.md").read_text().splitlines()]
series = [("T535: five words", {s: T554[f"t535|{s}"]["partner"] for s in range(610, 615)}),
          ("T554: per-sheet tables", {s: T554[f"sheet|{s}"]["partner"] for s in range(740, 745)}),
          ("T567: whole-sheet memory", {s: T567[str(s)]["partner"] for s in range(820, 825)}),
          ("T303: loose-sheet word copyist", {int(r[2]): float(r[3]) for r in rows if len(r) == 5 and r[1] == "sheets as units, shuffled"}),
          ("T577 baseline: c 0, word-bounded", {s: book("c000w", s)["partner"] for s in SEEDS}),
          ("T577: copies, c .5", {s: book("c050", s)["partner"] for s in SEEDS}),
          ("T577: copies, c 1.0", {s: book("c100", s)["partner"] for s in SEEDS})]

md = ["## T577: when a Latin word comes round again, the scribe copies its cipher from the open sheet", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. Plan: `plan.md`; controls: `controls.md`.",
      "c 1.0 is the registered arm. c .5 and the c 0 word-bounded baseline are descriptive.",
      "", "### Sheet map (d2 x 1000, one book = A plus B per seed)", "",
      "| Text | Seed | Partner excess | inside -16.59 to -7.72 | Nesting slope | Partner A / B |", "|---|---:|---:|---|---:|---:|",
      f"| Voynich | - | {VS['partner']:+.2f} | yes | {VS['slope']:+.3f} | {VS['partner_A']:+.2f} / {VS['partner_B']:+.2f} |"]
for a, name in NAMES.items():
    for s in SEEDS:
        x = book(a, s)
        md.append(f"| {name} | {s} | {x['partner']:+.2f} | {'yes' if inside(x['partner']) else 'no'} | {x['slope']:+.3f} | {x['partner_A']:+.2f} / {x['partner_B']:+.2f} |")
    mx = lambda k: med(book(a, s)[k] for s in SEEDS)
    md.append(f"| **{name}** | median | {mx('partner'):+.2f} | {sum(inside(book(a, s)['partner']) for s in SEEDS)}/5 | {mx('slope'):+.3f} | "
              f"{mx('partner_A'):+.2f} / {mx('partner_B'):+.2f} |")
md += ["", "| Partner excess, median of five seeds | Value |", "|---|---:|", f"| Voynich | {VS['partner']:+.2f} |",
       *(f"| {n} | {med(d.values()):+.2f} |" for n, d in series)]


def row(name, seed, x):
    g, t, miss = x["gates"], x["t448"], x.get("misses")
    pct = lambda k: f"{x[k]:.1%}" if k in x else "-"
    return (f"| {name} | {seed} | {pct('recovered')} | {pct('copied_words')} | {pct('copied_spellings')} | {t['drift'][0]:+.3f} (p {t['drift'][1]:.3f}) | "
            f"{x['near']:+.1%} | {g['edge']:+.3f} | {g['single']:.1%} | {g['h2c']:.3f} / {g['h2g']:.3f} | {t['types']:,.0f} | "
            + ("- |" if miss is None else f"{len(miss)}: {', '.join(miss)} |"))


fmt = lambda k, v: f"{v[0]:+.3f}" if k == "drift" else f"{v:,.0f}" if k == "types" else f"{v:+.3f}"
for L in "BA":
    md += ["", f"### Section {L}: reader, copying, drift, gates and misses", "",
           "| Text | Seed | Reader | Words copied | Spellings copied | Drift rho | Near-repeat excess | Edge excess (gates) | Singletons | h2 chars / glyphs | Types per 10k | T448 missed |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|", row(f"Voynich {L}", "-", V[L])]
    for a, name in NAMES.items():
        xs = [run(a, L, s) for s in SEEDS]
        md += [row(name, s, x) for s, x in zip(SEEDS, xs)]
        g = lambda k: med(x["gates"][k] for x in xs)
        m = lambda k: med(x[k] for x in xs)
        md.append(f"| **{name}** | median | {m('recovered'):.1%} | {m('copied_words'):.1%} | {m('copied_spellings'):.1%} | "
                  f"{med(x['t448']['drift'][0] for x in xs):+.3f} | {m('near'):+.1%} | {g('edge'):+.3f} | {g('single'):.1%} | "
                  f"{g('h2c'):.3f} / {g('h2g'):.3f} | {med(x['t448']['types'] for x in xs):,.0f} | {med(len(x['misses']) for x in xs):g} |")
for L in "BA":
    md += ["", f"### Section {L}: the 12 T448 traits (x marks a miss)", "",
           "| Text | Seed | " + " | ".join(KEYS) + " |", "|---|---:|" + "---:|" * len(KEYS),
           f"| Voynich {L} | - | " + " | ".join(fmt(k, V[L]["t448"][k]) for k in KEYS) + " |"]
    for a, name in NAMES.items():
        md += [f"| {name} | {s} | " + " | ".join(fmt(k, run(a, L, s)["t448"][k]) + (" x" if k in run(a, L, s)["misses"] else "") for k in KEYS) + " |" for s in SEEDS]
        md.append(f"| **{name}** | median | " + " | ".join(fmt(k, [med(run(a, L, s)["t448"][k][0] for s in SEEDS)] if k == "drift"
                  else med(run(a, L, s)["t448"][k] for s in SEEDS)) for k in KEYS) + " |")
r = R["rule"]
low = min(run("c100", L, s)["recovered"] for L in "AB" for s in SEEDS)
md += ["", "## Verdict (c 1.0)", "",
       f"- Partner excess inside the Voynich interval: {r['partner inside, seeds']}/5 seeds (favored needs 3, refuted at 1 or fewer).",
       f"- Nesting slope below +6.47: {r['slope below nesting, seeds']}/5 seeds (needs 5).",
       f"- Drift matches: A {r['drift matches']['A']}/5, B {r['drift matches']['B']}/5 (needs 3).",
       f"- Median misses: B {r['median misses']['B']:g} (at most 1), A {r['median misses']['A']:g} (at most 2).",
       f"- Lowest recovery over the ten verdict texts: {low:.2%}.",
       f"- Descriptive texts under 99% or otherwise flagged: {', '.join(R['flagged']) or 'none'}.",
       f"- Verdict: **{R['verdict']}**"]
(out / "t577.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

svg = Svg(900)
top = caption(svg, 16, 22, "Partner-leaf excess: how alike the two leaves of one sheet are",
              "Further left is more alike than their binding distance predicts. One marker per seed; the tick is the median.")
x0, y0, pw, ph = 250, top + 16, 610, 340
items = [("Voynich", {"all": VS["partner"]})] + series
allx = [v for _, d in items for v in d.values()] + list(VCI)
xr = (min(-18, min(allx) - 1.5), max(3, max(allx) + 1.5))
sign = lambda v: f"{v:+.0f}" if v else "0"
xm, ym = axes(svg, x0, y0, pw, ph, xr, (0, len(items)), "partner-leaf excess (d2 x 1000), lower is more alike", "model",
              xfmt=sign, yfmt=lambda v: "")
for e in VCI: svg.line(xm(e), y0, xm(e), y0 + ph, SERIES[0])
svg.line(xm(0), y0, xm(0), y0 + ph, INK_SOFT)
for i, (name, d) in enumerate(items):
    y = ym(len(items) - i - .5)
    color = SERIES[0] if not i else SERIES[1] if name.startswith("T577") else SERIES[3] if name.startswith("T303") else SERIES[-1]
    svg.text(x0 - 36, y + 4, name, size=11, fill=INK, anchor="end")
    if i: svg.line(xm(med(d.values())), y - 11, xm(med(d.values())), y + 11, INK, 2)
    for k, (s, v) in enumerate(sorted(d.items(), key=lambda t: t[1])):
        marker(svg, "diamond" if not i else "circle", xm(v), y + ((k % 3) - 1) * (7 if i else 0), color, f"{name}, seed {s}: {v:+.2f}")
callout(svg, xm(VS["partner"]), ym(len(items) - .5), f"Voynich {VS['partner']:+.2f}, lines: 95% interval", dx=70, dy=2)
m = med(series[-1][1].values())
callout(svg, xm(m), ym(.5), f"copies, c 1.0: median {m:+.2f}", dx=-150 if m > -6 else 70, dy=-2)
better_arrow(svg, x0 + pw - 20, y0 - 8, x0 + pw - 150, y0 - 8, label="partners alike")
height = footnote(svg, ["Voynich: ZL3b-n.txt", "T303: t303_sheet_map.py (21-25); T535: 610-614; T554: 740-744; T567: 820-824",
                        "T577: t577_sheet_copy.py (870-874)"], host_specs(), [], y0 + ph + 50)
(out / "t577.svg").write_text(svg.finish(height))
