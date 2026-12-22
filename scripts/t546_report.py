"""T546 report and graph from t546.json. Usage: t546_report.py REPO BIBLES WORK DL OUTDIR (results/t546)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

out = Path(sys.argv[5]); R = json.load(open(out / "t546.json")); V = R["voynich"]
P44 = json.load(open(out.parent / "t544/t544.json"))["runs"]
SEEDS, FIT, ARMS = range(680, 685), range(480, 483), ("half", "cell")
CELLS = [(.95, .1), (.95, .3), (.85, .1), (.85, .3)]
chosen = {m: tuple(R["arms"][m]["chosen"]) for m in ARMS if "chosen" in R["arms"][m]}
new = {m: {L: [R["runs"][f"verdict|{m}|{L}|{c[0]}|{c[1]}|{s}"] for s in SEEDS] for L in "BA"} for m, c in chosen.items()}
grid = {m: {c: [R["runs"][f"grid|{m}|B|{c[0]}|{c[1]}|{s}"] for s in FIT] for c in CELLS} for m in ARMS}
old = {L: [P44[f"verdict|{L}|0.85|0.1|{s}"] for s in range(660, 665)] for L in "BA"}
med = lambda xs, f: statistics.median(f(x) for x in xs)
final = lambda y, k: y["pen"]["ends"].get(k + " final", 0) / y["pen"]["ends"][k] if y["pen"]["ends"].get(k) else float("nan")
COLS = (("Reader", lambda y: y["recovered"], "{:.2%}"), ("Edge MI excess", lambda y: y["gates"]["edge"], "{:+.3f}"),
        ("R", lambda y: y["t448"]["R"], "{:.3f}"), ("Singletons", lambda y: y["gates"]["single"], "{:.1%}"),
        ("Split share", lambda y: y["split"], "{:.1%}"), ("T529 ratio", lambda y: y["t529"]["ratio"], "{:.2f}"),
        ("Regular-join share", lambda y: y["join"], "{:.1%}"), ("Types per 10k", lambda y: y["t448"]["types"], "{:,.0f}"),
        ("Word-length CV", lambda y: y["t448"]["CV"], "{:.3f}"), ("h2 chars", lambda y: y["gates"]["h2c"], "{:.3f}"),
        ("h2 glyphs", lambda y: y["gates"]["h2g"], "{:.3f}"), ("T448 missed", lambda y: len(y["misses"]), "{:g}"))
head = lambda first: ["", f"| {first} | " + " | ".join(c[0] for c in COLS) + " |", "|---|" + "---:|" * len(COLS)]


def voy(L):
    cells = []
    for n, f, fm in COLS:
        cells.append("-" if n in ("Reader", "T448 missed") else fm.format(f(V[L])))
    return f"| Voynich {L} | " + " | ".join(cells) + " |"


row = lambda name, xs: f"| {name} | " + " | ".join(fm.format(med(xs, f)) for _, f, fm in COLS) + " |"
fin = R["final"]
md = ["## T546: the scribe lifts his pen after a unit that ends in a word-final glyph", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. T539's scribe writing "
      "half-word units (T544), with a space after a written unit at chance p_f if its last glyph is in the final set "
      f"({' '.join(sorted(fin))}), else p_o. Two arms, both fixed in `plan.md`: **half** (primary) applies the rule to every "
      "half-word unit; **cell** (secondary) only to whole table entries, never lifting between prefix and suffix. "
      "Controls: `controls.md`."]
for m in ARMS:
    A = R["arms"][m]
    md += ["", f"## Arm {m}" + (" (primary)" if m == "half" else " (secondary)"), "",
           f"Verdict: **{A['verdict']}**." + (f" Chosen on B: p_f {chosen[m][0]}, p_o {chosen[m][1]}." if m in chosen else " No cell chosen."),
           "", "### Grid, B, seeds 480-482 (medians)", *head("p_f, p_o"), voy("B")]
    md += [row(f"{a}, {b}", grid[m][a, b]) for a, b in CELLS]
    md.append(row("T544 .85/.1, seeds 660-664", old["B"]))
    if m not in chosen: continue
    for L in "BA":
        md += ["", f"### Section {L}, seeds 680-684", *head("Text"), voy(L)]
        md += [row(f"Seed {s}", [x]) for s, x in zip(SEEDS, new[m][L])] + [row("Median", new[m][L]), row("T544 median", old[L])]
    for L in "BA":
        md += ["", f"### T448 traits, section {L}", "", "| Trait | Voynich | " + " | ".join(map(str, SEEDS)) + " | Seeds matching |",
               "|---|---:|" + "---:|" * 6]
        for k in T448.KEYS:
            md.append(f"| {SC.LABEL[k]} | {SC.fmt(k, V[L]['t448'][k])} | " +
                      " | ".join(SC.fmt(k, x["t448"][k]) + ("" if k not in x["misses"] else " ✗") for x in new[m][L])
                      + f" | {sum(k not in x['misses'] for x in new[m][L])}/5 |")
    md += ["", "### Written words (medians of the verdict seeds)", "",
           "| Section | Written words | Units ending a table entry in a final glyph | Prefix halves ending in a final glyph | 4+ half-units | Pairs split |",
           "|---|" + "---:|" * 5]
    for L in "BA":
        pre = med(new[m][L], lambda y: final(y, "prefix"))
        md.append(f"| {L} | {med(new[m][L], lambda y: y['pen']['tokens']):,.0f} | {med(new[m][L], lambda y: final(y, 'end')):.1%} | "
                  + (f"{pre:.1%}" if pre == pre else "-") + f" | {med(new[m][L], lambda y: y['pen']['four or more']):.1%} | "
                  f"{med(new[m][L], lambda y: y['pen'].get('pair split', 0)):,.0f} |")
    md += ["", "### Checks", "", "| Check | B | B passes | A | A passes |", "|---|---:|---|---:|---|"]
    for name, k, ok, fm in (("Split share within 25%", "split", "split_ok", "{:.1%}"), ("Singletons within 10%", "single", "single_ok", "{:.1%}"),
                            ("Edge in band, seeds of 5 (>= 4)", "edge", "edge_ok", "{:g}"), ("R in band, seeds of 5 (>= 4)", "R", "R_ok", "{:g}"),
                            ("Median misses (B <= 2, A <= 3)", "misses", "misses_ok", "{:g}")):
        md.append(f"| {name} | " + " | ".join(f"{fm.format(A['checks'][L][k])} | {'yes' if A['checks'][L][ok] else 'no'}" for L in "BA") + " |")
    md += ["", f"Lowest recovery over the arm's ten verdict texts: {min(x['recovered'] for L in 'BA' for x in new[m][L]):.2%}. "
           f"Cells keeping split share within 50% with edge in band: {len(A['keeps'])} of 4."]
md += ["", "Graph: `t546.svg` (`scripts/t546_report.py`)."]
READING = """
## Reading (exploratory, decides nothing)

- The two arms fail in opposite ways. The glyph rule at every half-unit keeps T544's split share. The rule at whole table entries keeps edge coupling and R at Voynich B levels. Neither does both.
- Half arm against T544: edge excess falls only a little (B +0.319 from +0.344, A +0.238 from +0.244), and so does R (B 0.176 from 0.195). B edge is now in band on 5/5 seeds; R is not (1/5), and A has neither (0/5).
- Half arm also brings types per 10k into band on all ten texts (2,640 and 2,722 against T544's 3,585 and 3,682) and raises the end lock to 0.78/0.80 (Voynich 0.81/0.78). h2 falls from 2.34 to 2.20 characters in B (Voynich 2.00).
- Its costs: word-pair MI is about double the Voynich on all ten texts, B near-repeats fall below the band (0/5), and the T529 ratio drops from T544's 0.71 to 0.46. Word-length CV stays near 0.50.
- Why: about 91% of table entries end in a final glyph against 19% of prefix halves. The glyph rule is therefore close to T544's blind rule in where it lifts, but the lifts now follow the glyph.
- Cell arm: the same 91% means few spaces are dropped between entries, so split share stays at 22.7% (B) and 16.0% (A) and singletons run high (78%). Its B texts miss only types and word-length CV.
"""
(out / "t546.md").write_text("\n".join(md) + "\n" + READING)
print("\n".join(md))

NAMES = ["T544", *(f"{a:g}".lstrip("0") + " / " + f"{b:g}".lstrip("0") for a, b in CELLS), "680-684"]
COL = (("B", dg.SERIES[0], "circle", -.12), ("A", dg.SERIES[1], "square", .12))
svg = dg.Svg(900)
dg.caption(svg, 16, 24, "Pen lifts that depend on the last glyph: split share, one-off words, edge coupling",
           "Dots: single texts. T544: blind lifts (.85 / .1). Middle: p_f / p_o on B fit seeds. Last: chosen cell, fresh seeds.")
dg.legend(svg, 880, 62, [("cipher B", dg.SERIES[0]), ("cipher A", dg.SERIES[1])])
PW, PH, TOP = 330, 190, 116
PANELS = (("Split share of one-off word types", "split share (%)", lambda y: y["split"], (0, .65), "{:.0%}"),
          ("Singletons: word types used once", "singletons (% of types)", lambda y: y["gates"]["single"], (.45, .9), "{:.0%}"),
          ("Edge MI excess between words", "edge MI excess (bits)", lambda y: y["gates"]["edge"], (0, .65), "{:.2f}"))
for p, (title, label, f, lim, yfmt) in enumerate(PANELS):
    for q, m in enumerate(ARMS):
        x0, top = 62 + q * 450, TOP + p * (PH + 72)
        svg.text(x0, top - 8, f"{title} — {m} arm", size=11, fill=dg.INK)
        X, Y = dg.axes(svg, x0, top, PW, PH, (-.5, len(NAMES) - .5), lim, "p_f / p_o", label, xfmt=lambda v: "",
                       yfmt=lambda v, yfmt=yfmt: yfmt.format(v))
        for i, name in enumerate(NAMES): svg.text(X(i), top + PH + 14, name, size=10, anchor="middle")
        for L, col, _, _ in COL:
            v = f(V[L]); svg.line(x0, Y(v), x0 + PW, Y(v), col, 1.5)
            svg.text(x0 + PW + 3, Y(v) + {"B": -3, "A": 10}[L] * (1 if f(V["B"]) >= f(V["A"]) else -1), f"Voy. {L}", size=10)
        cols = [old, *({"B": grid[m][c]} for c in CELLS), new.get(m, {})]
        for i, d in enumerate(cols):
            for L, col, shape, shift in COL:
                for k, y in enumerate(d.get(L, [])):
                    dg.marker(svg, shape, X(i + shift + (k - (len(d[L]) - 1) / 2) * .05), Y(f(y)), col, f"{m} {NAMES[i]}, {L}: {f(y):.3f}")
        if m in chosen:
            i = 1 + CELLS.index(chosen[m]); v = med(grid[m][chosen[m]], f)
            dg.callout(svg, X(i - .12), Y(v), "chosen", dx=-12, dy=-34 if Y(v) > top + 50 else 40)
height = dg.footnote(svg, ["scripts/t546_final_pen_lift.py; t544 results", "Latin Bible, first 56,000 letters",
                           "seeds: T544 660-664, T546 480-482 and 680-684"], dg.host_specs(),
                     ["not a blind design: every earlier part was chosen after its own runs"], TOP + 3 * (PH + 72) + 6,
                     "github.com/nmoinvaz/voynich-log")
(out / "t546.svg").write_text(svg.finish(height))
