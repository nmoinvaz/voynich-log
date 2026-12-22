"""T550 grid tables and heat map after the failed recovery control: generated texts only, nothing compared
with the Voynich. Usage: t550_report.py results/t550"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1])
G = json.loads((out / "grid.json").read_text())
S, F, FIT = (2, 2.5, 3, 3.5), (.06, .1, .15, .2), range(480, 483)
CARDS = {2: "44 4 1 1 1 1", 2.5: "46 2 1 1 1 1", 3: "47 1 1 1 1 1", 3.5: "47 1 1 1 1 1"}
TRAITS = [("edge", "Edge MI", "{:+.3f}"), ("R", "R", "{:.2f}"), ("reset", "Reset", "{:.2f}"), ("wordmi", "Word MI", "{:+.3f}"),
          ("near", "Near", "{:+.1%}"), ("oneedit", "One-edit", "{:.1%}"), ("halves", "Halves", "{:+.3f}"), ("drift", "Drift rho", "{:+.2f}"),
          ("types", "Types", "{:,.0f}"), ("MF", "End lock", "{:+.3f}"), ("CV", "Length CV", "{:+.3f}"), ("Rlast", "R last", "{:+.3f}")]
med = statistics.median
cells = {(s, f): [G[f"B_s{round(s * 10)}_f{round(f * 100):02d}_seed{i}"] for i in FIT] for s in S for f in F}
m = lambda k, get: med(map(get, cells[k]))
types, split, single = (lambda x: x["t448"]["types"]), (lambda x: x["split"]), (lambda x: x["gates"]["single"])

md = ["## T550: deck exponent s by run-together rate f, section B", "",
      "**Control-failed**: the fit did not recover a hidden setting (`controls.md`), so no cell is fitted, chosen or compared "
      "with the Voynich, and no verdict seeds were run. Below are measures of the generated texts only.", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. T535's scribe (r .05, h .4, "
      "q .70). Medians of seeds 480-482; the reader is the lowest of the three. Texts: `grid/`, `hidden/`.", "",
      "| s | Cards, six tables | f | Reader | Types per 10k | Singletons | Split | h2 chars / glyphs | Edge excess | Slot tokens / types |",
      "|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
for (s, f) in cells:
    k = (s, f)
    md.append(f"| {s} | {CARDS[s]} | {f} | {min(x['recovered'] for x in cells[k]):.2%} | {m(k, types):,.0f} | {m(k, single):.1%} | {m(k, split):.1%} | "
              f"{m(k, lambda x: x['gates']['h2c']):.3f} / {m(k, lambda x: x['gates']['h2g']):.3f} | {m(k, lambda x: x['gates']['edge']):+.3f} | "
              f"{m(k, lambda x: x['tok_R']):.1f} / {m(k, lambda x: x['typ_R']):.1f} |")
md += ["", "### The 12 T448 traits (medians)", "", "| s | f | " + " | ".join(t[1] for t in TRAITS) + " |", "|---:|---:|" + "---:|" * 12]
for (s, f) in cells:
    vals = [fmt.format(m((s, f), lambda x: x["t448"][k][0] if k == "drift" else x["t448"][k])) for k, _, fmt in TRAITS]
    md.append(f"| {s} | {f} | " + " | ".join(vals) + " |")
(out / "t550.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

CW, CH, X0 = 108, 34, 70
svg = dg.Svg(520)
dg.caption(svg, 16, 24, "Section B: word types follow the joins, hardly the deck", "Medians of seeds 480-482. Darker is higher. Generated texts only.")
y = 100
for title, get, show in (("Word types per 10k tokens", types, "{:,.0f}"), ("Split share of one-off words", split, "{:.1%}"),
                         ("Singletons, share of word types", single, "{:.1%}")):
    val = {k: m(k, get) for k in cells}
    lo, hi = min(val.values()), max(val.values())
    svg.text(16, y - 18, title, size=12, fill=dg.INK)
    dg.heat_header(svg, X0, y, [("run-together rate f", f"{f:g}") for f in F], CW)
    top = y + 24
    for r, s in enumerate(S):
        svg.text(X0 - 8, top + r * CH + CH / 2 + 4, f"s {s:g}", size=11, fill=dg.INK, anchor="end")
        for c, f in enumerate(F):
            x, yy = X0 + c * CW, top + r * CH
            svg.add(f'<g><title>s {s:g}, f {f:g}: {show.format(val[s, f])}</title><rect x="{x + 1}" y="{yy + 1}" width="{CW - 2}" height="{CH - 2}" '
                    f'rx="3" fill="{dg.SERIES[0]}" fill-opacity="{.08 + .47 * (val[s, f] - lo) / ((hi - lo) or 1):.2f}"/>')
            svg.text(x + CW / 2, yy + CH / 2 + 4, show.format(val[s, f]), size=11, fill=dg.INK, anchor="middle", tabular=True)
            svg.add("</g>")
    svg.add(f'<rect x="{X0}" y="{top + 2 * CH}" width="{4 * CW}" height="{2 * CH}" fill="none" stroke="{dg.INK}" stroke-width="1.5" stroke-dasharray="5 4"/>')
    y = top + 4 * CH + 60
svg.text(X0, y - 40, "dashed: s 3 and s 3.5 deal the same cards; all 12 text pairs are byte-identical", size=11, fill=dg.INK)
height = dg.footnote(svg, ["scripts/t550_budget.py on T535's scribe", "Latin Bible, first 56,000 letters", "B seeds 480-482"],
                     dg.host_specs(), ["control-failed: the fit did not recover a hidden setting"], y - 10, "github.com/nmoinvaz/voynich-log")
(out / "t550.svg").write_text(svg.finish(height))
