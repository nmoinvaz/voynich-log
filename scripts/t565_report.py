"""T565 tables and graph. Usage: t565_report.py results/t565 REPO BIBLES DL"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1])
load = lambda n: json.loads((out / n).read_text()) if (out / n).exists() else {}
G, AG, VER, RES = load("grid.json"), load("agrid.json"), load("verdict.json"), load("t565.json")
T535 = json.loads((out.parent / "t535/t535.json").read_text())["runs"]
K, FIT, SEEDS = (6, 4, 3, 2), range(480, 483), range(800, 805)
CARDS = {int(n.split("_k")[1].split("_")[0]): x["cards"] for n, x in G.items() if "cards" in x}
TRAITS = [("edge", "Edge MI", "{:+.3f}"), ("R", "R", "{:.2f}"), ("reset", "Reset", "{:.2f}"), ("wordmi", "Word MI", "{:+.3f}"),
          ("near", "Near", "{:+.1%}"), ("oneedit", "One-edit", "{:.1%}"), ("halves", "Halves", "{:+.3f}"), ("drift", "Drift rho", "{:+.2f}"),
          ("types", "Types", "{:,.0f}"), ("MF", "End lock", "{:+.3f}"), ("CV", "Length CV", "{:+.3f}"), ("Rlast", "R last", "{:+.3f}")]
GATES = [("edge", "Edge excess", "{:+.3f}"), ("single", "Singletons", "{:.1%}"), ("h1c", "H1 chars", "{:.3f}"), ("h1g", "H1 glyphs", "{:.3f}"),
         ("h2c", "h2 chars", "{:.3f}"), ("h2g", "h2 glyphs", "{:.3f}")]
med = statistics.median
trait = lambda k: (lambda x: x["t448"][k][0] if k == "drift" else x["t448"][k])
types, single, split = trait("types"), (lambda x: x["gates"]["single"]), (lambda x: x["split"])

groups = []  # (label, section, k, texts)
for L, src, seeds, tag in (("B", G, FIT, "fit"), ("A", AG, FIT, "descriptive"), ("B", VER, SEEDS, "verdict"), ("A", VER, SEEDS, "verdict")):
    for k in K:
        names = [(f"{L}_k{k}_seed{i}") for i in seeds]
        if all(n in src and "undecodable" not in src[n] for n in names):
            groups.append((f"{L} k {k}, {tag}", L, k, tag, [src[n] for n in names]))
rows = [(label, xs) for label, _, _, _, xs in groups]
voy = RES.get("voynich", {})


def table(heads, cols, voy_cell):
    md = ["| Text | " + " | ".join(heads) + " |", "|---|" + "---:|" * len(heads)]
    for L in "BA":
        if L in voy: md.append(f"| Voynich {L} | " + " | ".join(voy_cell(voy[L], c) for c in cols) + " |")
    for label, xs in rows:
        md.append(f"| {label} | " + " | ".join(c[1](xs) for c in cols) + " |")
    return md


def cell(get, fmt, agg=med): return lambda xs: fmt.format(agg(map(get, xs)))


main = [("types", cell(types, "{:,.0f}"), types, "{:,.0f}"), ("single", cell(single, "{:.1%}"), single, "{:.1%}"),
        ("split", cell(split, "{:.1%}"), split, "{:.1%}"), ("h2c", cell(lambda x: x["gates"]["h2c"], "{:.3f}"), lambda x: x["gates"]["h2c"], "{:.3f}"),
        ("h2g", cell(lambda x: x["gates"]["h2g"], "{:.3f}"), lambda x: x["gates"]["h2g"], "{:.3f}"),
        ("reader", cell(lambda x: x["recovered"], "{:.2%}", min), None, None),
        ("slot", lambda xs: f"{med(x['tok_R'] for x in xs):.1f} / {med(x['typ_R'] for x in xs):.1f}", None, None)]
md = ["## T565: T535's scribe with k of his six tables on the desk", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. r .05, h .4, f .08. "
      "Medians over seeds (fit and descriptive 480-482, verdict 800-804); the reader is the lowest.", "",
      "Cards dealt: " + "; ".join(f"k {k}: " + ", ".join(f"{t} {n}" for t, n in CARDS[k].items()) for k in K if k in CARDS) + ".", ""]
if RES: md += [f"Verdict: **{RES['verdict']}**; picked k: {RES['chosen']}.", ""]
md += ["### Vocabulary, h2 and reader", ""]
md += table(["Types per 10k", "Singletons", "Split share", "h2 chars", "h2 glyphs", "Reader", "Slot regular tokens / types"], main,
            lambda v, c: c[3].format(c[2](v)) if c[2] else (f"{v['tok_R']:.1f} / {v['typ_R']:.1f}" if c[0] == "slot" else "-"))
md += ["", "### The 12 T448 traits", ""]
md += table([t[1] for t in TRAITS], [(k, cell(trait(k), f), trait(k), f) for k, _, f in TRAITS], lambda v, c: c[3].format(c[2](v)))
md += ["", "### gates.py", ""]
md += table([t[1] for t in GATES], [(k, cell(lambda x, k=k: x["gates"][k], f), k, f) for k, _, f in GATES], lambda v, c: c[3].format(v["gates"][c[2]]))
if voy:
    md += ["", "### Traits missed (of 12), per seed", "", "| Text | Misses, median | Per seed |", "|---|---:|---|"]
    argv, sys.argv = sys.argv, ["", sys.argv[2], sys.argv[3], ".", sys.argv[4]]
    import t448_abbreviated_latin as T448
    sys.argv = argv
    for label, L, _, _, xs in groups:
        miss = [T448.misses(x["t448"], voy[L]["t448"]) for x in xs]
        md.append(f"| {label} | {med(map(len, miss)):g} | " + "; ".join(", ".join(m) or "none" for m in miss) + " |")
if voy:
    m = RES["medians"]
    md += ["", "## Verdict", "", *(f"- {L}: types {m[L]['types']:,.0f} ({m[L]['types'] / voy[L]['t448']['types'] - 1:+.1%}), singletons {m[L]['singletons']:.1%}, "
                                   f"split share {m[L]['split']:.1%}, median misses {m[L]['misses']:g}; within band: {', '.join(m[L]['holds'])}." for L in "BA"),
           f"- **{RES['verdict']}**: B types are past 10% and B misses past 2; A split share is past 25% and A misses past 3.",
           "- k 2 is undecodable: every seed finds no unambiguous spelling for the pair ee.",
           "", "## Reading (exploratory, decides nothing)", "",
           "- Fewer tables do lower word types, and split share rises with the same joins.",
           "- Edge coupling halves at k 4 and k 3, and Edge MI and R miss on every verdict text.",
           "- The likely cause, not tested: r2 names gamma1 after y, and that table is put away, so the commonest final glyph no "
           "longer steers the next word. A chart rewritten for the kept tables would be a new registration."]
(out / "t565.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

svg = dg.Svg(900)
dg.caption(svg, 16, 24, "Fewer tables on the desk: word types and one-off words against k",
           "Points: medians of seeds 480-482 (A after the verdict, descriptive). Dashed: the Voynich.")
BLUE, ORANGE = dg.SERIES[0], dg.SERIES[1]
COL = {"B": BLUE, "A": ORANGE}
dg.legend(svg, 880, 62, [("section B", BLUE), ("section A", ORANGE)])
svg.text(16, 66, "circle: T565; diamond: T535 (k 6, seeds 610-614); square: verdict seeds 800-804; k 2: no unambiguous spelling, no text", size=11, fill=dg.INK_SOFT)
for i, (title, key, get, ylab, fmt) in enumerate((("Word types per 10k tokens", "types", types, "types per 10k (count)", "{:,.0f}"),
                                                   ("Singletons", "single", single, "one-off types (share of types)", "{:.1%}"))):
    x, y, w, h = 70 + i * 440, 100, 340, 300
    pts = {(L, k, tag): med(map(get, xs)) for _, L, k, tag, xs in groups}
    old = {L: med(map(get, [T535[f"full|{L}|{s}"] for s in range(610, 615)])) for L in "BA"}
    ref = {L: get(voy[L]) for L in "BA" if L in voy}
    vals = [*pts.values(), *old.values(), *ref.values()]
    pad = (max(vals) - min(vals)) * .12
    lim = (min(vals) - pad, max(vals) + pad)
    svg.text(x, y - 12, title, size=12, fill=dg.INK)
    X, Y = dg.axes(svg, x, y, w, h, (1.5, 6.5), lim, "tables on the desk, k", ylab,
                   xfmt=lambda v: f"{v:g}" if v == int(v) else "", yfmt=(lambda v: f"{v:,.0f}") if key == "types" else (lambda v: f"{v:.0%}"))
    for L, v in ref.items():
        svg.add(f'<line x1="{x}" y1="{Y(v):.1f}" x2="{x + w}" y2="{Y(v):.1f}" stroke="{COL[L]}" stroke-width="1.5" stroke-dasharray="6 4"/>')
        svg.text(x + 4, Y(v) - 4, f"Voynich {L} {fmt.format(v)}", size=10, fill=dg.INK)
    for L in "BA":
        line = sorted((k, v) for (l, k, tag), v in pts.items() if l == L and tag != "verdict")
        for (a, va), (b, vb) in zip(line, line[1:]): svg.line(X(a), Y(va), X(b), Y(vb), COL[L], 2)
        for k, v in line: dg.marker(svg, "circle", X(k), Y(v), COL[L], f"{L}, k {k}: {fmt.format(v)}")
        dg.marker(svg, "diamond", X(6) + 14, Y(old[L]), COL[L], f"T535 {L}: {fmt.format(old[L])}")
        for (l, k, tag), v in pts.items():
            if l == L and tag == "verdict": dg.marker(svg, "square", X(k) - 14, Y(v), COL[L], f"{L} verdict, k {k}: {fmt.format(v)}")
    if RES.get("chosen") and ("B", RES["chosen"], "fit") in pts:
        k = RES["chosen"]; dg.callout(svg, X(k), Y(pts["B", k, "fit"]), f"picked: k {k}", dx=24, dy=30)
height = dg.footnote(svg, ["scripts/t565_fewer_tables.py on T535's scribe", "Latin Bible, first 56,000 letters"], dg.host_specs(),
                     ["not a blind design: the lever was chosen after T550"], 460, "github.com/nmoinvaz/voynich-log")
(out / "t565.svg").write_text(svg.finish(height))
