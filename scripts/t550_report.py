"""T550 tables and heat map from grid.json, verdict.json and t550.json. Usage: t550_report.py results/t550"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1])
load = lambda n: json.loads((out / n).read_text())
R, G, W = load("t550.json"), load("grid.json"), load("verdict.json")
V, chosen = R["voynich"], tuple(R["chosen"])
S, F, FIT, SEEDS = (2, 2.5, 3, 3.5), (.06, .1, .15, .2), range(480, 483), range(710, 715)
med = statistics.median
key = lambda s, f, L, i: f"{L}_s{round(s * 10)}_f{round(f * 100):02d}_seed{i}"
TRAITS = ["edge", "R", "reset", "wordmi", "near", "oneedit", "halves", "drift", "types", "MF", "CV", "Rlast"]
LABEL = {"edge": "Edge MI", "R": "R", "reset": "Reset", "wordmi": "Word MI", "near": "Near", "oneedit": "One-edit",
         "halves": "Halves", "drift": "Drift rho", "types": "Types", "MF": "End lock", "CV": "Length CV", "Rlast": "R last"}


def miss(k, v, t):
    """Same bands as scorecard.match, from the traits the run stored."""
    return k in MISSES(v, t)


def MISSES(x, t):
    import scorecard as SC
    return [k for k in TRAITS if not SC.match(k, x[k], t[k])]


def fmt(k, v):
    if k == "drift": return f"{v[0]:+.2f}"
    if k == "types": return f"{v:,.0f}"
    if k in ("oneedit",): return f"{v:.1%}"
    if k == "near": return f"{v:+.1%}"
    if k in ("R", "reset"): return f"{v:.2f}"
    return f"{v:+.3f}"


def median_trait(xs, k):
    if k == "drift": return [med(x["t448"][k][n] for x in xs) for n in (0, 1)]
    return med(x["t448"][k] for x in xs)


def measures_row(x):
    g = lambda path: path(x)
    return (f"{x['t448']['types']:,.0f} | {x['gates']['single']:.1%} | {x['split']:.1%} | {x['gates']['h2c']:.3f} / {x['gates']['h2g']:.3f} | "
            f"{x['gates']['edge']:+.3f} | {x['near']:+.1%} | {x['t448']['drift'][0]:+.3f} | {x['tok_R']:.1f} / {x['typ_R']:.1f}")


def median_of(xs):
    m = lambda f: med(map(f, xs))
    return {"t448": {k: median_trait(xs, k) for k in TRAITS}, "split": m(lambda x: x["split"]), "near": m(lambda x: x["near"]),
            "gates": {k: m(lambda x: x["gates"][k]) for k in ("single", "h2c", "h2g", "edge")},
            "tok_R": m(lambda x: x["tok_R"]), "typ_R": m(lambda x: x["typ_R"])}


HEAD = "Types per 10k | Singletons | Split | h2 chars / glyphs | Edge excess | Near-repeat | Drift rho | Slot tokens / types"
cells = {(s, f): [G[key(s, f, "B", i)] for i in FIT] for s in S for f in F}
med_cell = {k: median_of(v) for k, v in cells.items()}

md = ["## T550: deck exponent s by run-together rate f", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. T535's scribe (r .05, h .4, "
      "q .70 B and .50 A). Plan: `plan.md`; controls: `controls.md`. Texts: `grid/`, and `<A|B>_seed71N`.", "",
      "### Grid, section B, medians of seeds 480-482", "",
      f"| s | f | Reader, lowest | {HEAD} | Misses | Gates |", "|---:|---:|---:|" + "---:|" * 8 + "---:|---|",
      f"| Voynich B | | | {measures_row(V['B'])} | - | - |"]
for (s, f), xs in cells.items():
    c = R["cells"][f"{s}|{f}"]
    md.append(f"| {s}{' *' if (s, f) == chosen else ''} | {f} | {c['reader']:.2%} | {measures_row(med_cell[s, f])} | {c['misses']:g} | "
              f"{'pass' if c['gates'] else 'fail'} |")
md += ["", "`*` chosen cell.", "", "### Grid, the 12 T448 traits (median; ✗ outside the Voynich B band)", "",
       "| s | f | " + " | ".join(LABEL[k] for k in TRAITS) + " |", "|---:|---:|" + "---:|" * 12,
       "| Voynich B | | " + " | ".join(fmt(k, V["B"]["t448"][k]) for k in TRAITS) + " |"]
for (s, f) in cells:
    t = med_cell[s, f]["t448"]; off = MISSES(t, V["B"]["t448"])
    md.append(f"| {s} | {f} | " + " | ".join(fmt(k, t[k]) + (" ✗" if k in off else "") for k in TRAITS) + " |")

md += ["", f"### Verdict seeds at s {chosen[0]}, f {chosen[1]}"]
for L in "BA":
    xs = [W[key(*chosen, L, i)] for i in SEEDS]
    md += ["", f"#### Section {L}{' (held out)' if L == 'A' else ''}", "", f"| Seed | Reader | {HEAD} | Misses | Missed |",
           "|---|---:|" + "---:|" * 8 + "---:|---|", f"| Voynich {L} | - | {measures_row(V[L])} | - | - |"]
    for i, x in zip(SEEDS, xs):
        off = MISSES(x["t448"], V[L]["t448"])
        md.append(f"| {i} | {x['recovered']:.2%} | {measures_row(x)} | {len(off)} | {', '.join(off) or '-'} |")
    md.append(f"| Median | {med(x['recovered'] for x in xs):.2%} | {measures_row(median_of(xs))} | {R['medians'][L]['misses']:g} | - |")
    md += ["", "| Trait | Voynich | " + " | ".join(map(str, SEEDS)) + " | Seeds matching |", "|---|---:|" + "---:|" * 6]
    for k in TRAITS:
        off = [k in MISSES(x["t448"], V[L]["t448"]) for x in xs]
        md.append(f"| {LABEL[k]} | {fmt(k, V[L]['t448'][k])} | " + " | ".join(fmt(k, x["t448"][k]) + (" ✗" if o else "") for x, o in zip(xs, off))
                  + f" | {5 - sum(off)}/5 |")

md += ["", "## Verdict", ""]
for L in "BA":
    m = R["medians"][L]
    md.append(f"- {L}: types {m['types']:,.0f} ({dg.pct(m['types'], V[L]['t448']['types'])}), singletons {m['singletons']:.1%} "
              f"({dg.pct(m['singletons'], V[L]['gates']['single'])}), split {m['split']:.1%} ({dg.pct(m['split'], V[L]['split'])}), "
              f"misses {m['misses']:g}, reader {m['reader']:.2%}. Held: {', '.join(m['holds']) or 'none'}.")
three = R["all_three"]
md += [f"- Grid cells holding types, singletons and split share at once: {', '.join(k.replace('|', ' / f ') for k in three) or 'none'}.",
       f"- Verdict: **{R['verdict']}**"]
(out / "t550.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

# heat map
CW, CH, X0, GAP = 112, 46, 90, 76
PANELS = [("Word types per 10k tokens (band 25%)", lambda x: x["t448"]["types"], .25, lambda v: f"{v:,.0f}"),
          ("Split share of one-off words (band 25%)", lambda x: x["split"], .25, lambda v: f"{v:.1%}"),
          ("Singletons, share of word types (band 10%)", lambda x: x["gates"]["single"], .10, lambda v: f"{v:.1%}")]
svg = dg.Svg(600)
dg.caption(svg, 16, 24, "Section B: deck exponent s against run-together rate f", "Change against Voynich B; medians of seeds 480-482.")
dg.heat_key(svg, 584, 60, better="within band", worse="outside")
y = 130
for title, get, band, show in PANELS:
    target = get(V["B"])
    val = {k: get(med_cell[k]) for k in cells}
    svg.text(16, y - 26, f"{title}; Voynich {show(target)}", size=12, fill=dg.INK)
    dg.heat_header(svg, X0, y - 10, [("run-together rate f", f"{f:g}") for f in F], CW)
    top = y + 14
    for r, s in enumerate(S):
        svg.text(X0 - 8, top + r * CH + CH / 2 + 4, f"s {s:g}", size=11, fill=dg.INK, anchor="end")
        for c, f in enumerate(F):
            x, yy = X0 + c * CW, top + r * CH
            change = (val[s, f] - target) / target * 100
            inside = abs(change) <= band * 100
            dg.heat_cell(svg, x, yy - 5, CW, CH, change, True, f"s {s}, f {f}: {show(val[s, f])} against {show(target)}",
                         lower_better=(change < 0) == inside)
            svg.text(x + CW / 2, yy + CH - 10, show(val[s, f]), size=9, anchor="middle", tabular=True)
            if (s, f) == chosen:
                svg.add(f'<rect x="{x + 2}" y="{yy - 3}" width="{CW - 4}" height="{CH - 4}" rx="3" fill="none" stroke="{dg.INK}" stroke-width="2.5"/>')
    # line where the value equals the Voynich's, interpolated between cell centers
    centre = lambda r, c: (X0 + (c + .5) * CW, top + (r + .5) * CH - 5)
    found = False
    for r in range(3):
        for c in range(3):
            quad = [(r, c), (r, c + 1), (r + 1, c + 1), (r + 1, c)]
            pts = []
            for a, b in zip(quad, quad[1:] + quad[:1]):
                va, vb = val[S[a[0]], F[a[1]]] - target, val[S[b[0]], F[b[1]]] - target
                if (va < 0) != (vb < 0):
                    t = va / (va - vb); (xa, ya), (xb, yb) = centre(*a), centre(*b)
                    pts.append((xa + t * (xb - xa), ya + t * (yb - ya)))
            for a, b in zip(pts[::2], pts[1::2]):
                found = True
                svg.add(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{dg.SERIES[0]}" stroke-width="3" stroke-dasharray="7 4"/>')
    svg.text(X0, top + 4 * CH + 10, "dashed: equals the Voynich value" if found else "no cell-to-cell crossing of the Voynich value", size=10)
    y = top + 4 * CH + GAP
svg.text(X0, y - 46, f"outlined: chosen cell, s {chosen[0]:g}, f {chosen[1]:g}", size=10, fill=dg.INK)
height = dg.footnote(svg, ["scripts/t550_budget.py on T535's scribe", "Latin Bible, first 56,000 letters", "B fit seeds 480-482"],
                     dg.host_specs(), ["not a blind design: scribe and grid chosen after earlier runs"], y - 10, "github.com/nmoinvaz/voynich-log")
(out / "t550.svg").write_text(svg.finish(height))
