"""Plot T441a: end lock against vocabulary size for designed scripts and the Voynich; prints the same numbers.
Usage: t441a_plot.py OUT.svg"""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from data_graphs import INK, INK_SOFT, SERIES, Svg, axes, better_hint, callout, caption, dodge_markers, footnote, host_specs, marker  # noqa: E402

rd = Path(__file__).parent.parent / "results" / "t441"
GROUPS = [("Voynich", SERIES[0], "diamond"), ("designed script, syllables as units", SERIES[1], "circle"),
          ("designed script or language, words as units", SERIES[2], "circle")]
pts = {g: [] for g, _, _ in GROUPS}; bars = {}
for ln in (rd / "t441a.md").read_text().splitlines():
    c = [x.strip() for x in ln.strip().strip("|").split("|")]
    if len(c) == 5 and re.fullmatch(r"0\.\d+", c[3]):
        g = GROUPS[1][0] if ("blocks" in c[0] or "syllables" in c[0]) else GROUPS[2][0]
        pts[g].append((c[0], float(c[4].replace(",", "")), float(c[3])))
    elif len(c) == 4 and re.fullmatch(r"(ZL|IT2a) [AB]", c[0]):
        pts["Voynich"].append((c[0], float(c[3].replace(",", "")), float(c[2])))
    m = re.match(r"(ZL|IT2a): V = ([\d.]+), T = ([\d,]+)", ln)
    if m: bars[m[1]] = (float(m[2]), float(m[3].replace(",", "")))
V, T = bars["ZL"]

print("| Group | Text | Distinct units per 10,000 | End lock |\n|---|---|---:|---:|")
for g, _, _ in GROUPS:
    for name, x, y in pts[g]: print(f"| {g} | {name} | {x:,.0f} | {y:.3f} |")

svg = Svg(900)
top = caption(svg, 16, 22, "A designed script reaches the Voynich's end lock only when its units are syllables, with a fifth of the Voynich's vocabulary",
              f"End lock (T402) against distinct units in 10,000 tokens. Dashed: the ZL bars, end lock {V:.3f} and .75 x {T:,.0f} units. Upper right reaches.")
x0, y0, pw, ph = 90, top + 20, 690, 380
xm, ym = axes(svg, x0, y0, pw, ph, (0, 4500), (0.2, 0.9), "distinct units per 10,000 tokens", "end lock (mean P(word-final | last symbol))",
              xfmt=lambda v: f"{v:,.0f}", yfmt=lambda v: f"{v:.1f}")
for px in range(int(xm(.75 * T)), int(x0 + pw), 12): svg.line(px, ym(V), min(px + 6, x0 + pw), ym(V), INK_SOFT)
for py in range(int(y0), int(ym(V)), 12): svg.line(xm(.75 * T), py, xm(.75 * T), min(py + 6, ym(V)), INK_SOFT)
place = {i: {n: (xm(x), ym(y)) for n, x, y in pts[g]} for i, (g, _, _) in enumerate(GROUPS)}
for i, sp in dodge_markers(place).items():
    g, color, shape = GROUPS[i]; vals = {n: (x, y) for n, x, y in pts[g]}
    for n, (px, py) in sp.items():
        x, y = vals[n]; marker(svg, shape, px, py, color, f"{n}: {x:,.0f} units, end lock {y:.3f}")
kb = next((x, y) for n, x, y in pts[GROUPS[1][0]] if "positional" in n)
callout(svg, xm(kb[0]), ym(kb[1]), "Korean syllable blocks, final jamo as own signs", dx=40, dy=-30)
ch = next((x, y) for n, x, y in pts[GROUPS[2][0]] if n.startswith("Cherokee"))
callout(svg, xm(ch[0]), ym(ch[1]), "Cherokee syllabary", dx=36, dy=28)
svg.text(xm(3150), ym(.87), "reaches the Voynich", size=11, fill=INK)
svg.text(xm(2380), ym(.735), "Voynich (ZL and IT2a, A and B)", size=11, fill=SERIES[0])
svg.text(xm(600), ym(.625), "designed script, syllables as units", size=11, fill=SERIES[1])
svg.text(xm(1600), ym(.285), "designed script or language, words as units", size=11, fill=SERIES[2])
better_hint(svg, x0, y0, pw, ph, "corner", label="Voynich-like")
height = footnote(svg, ["Voynich: ZL3b-n.txt, IT2a-n.txt (archive 816e49d8)", "Bibles: Christodoulopoulos corpus (dl/bible)", "t441a_designed_scripts.py"],
                  host_specs(), [], y0 + ph + 50)
out = Path(sys.argv[1]); out.write_text(svg.finish(height)); print(out)
