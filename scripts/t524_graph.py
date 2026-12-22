"""T524: each criterion and trait, ten seeds against Voynich A and B.
Usage: t524_graph.py REPO BIBLES WORK DL OUTDIR (reads OUTDIR/t524.json, writes OUTDIR/t524.svg)"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t448_abbreviated_latin as T448  # noqa: E402
from data_graphs import SERIES, SURFACE, INK, INK_SOFT, GRID, WARN, Svg, caption, footnote, host_specs, marker, nice_ticks  # noqa: E402

SC = T448.SC
OUT = Path(sys.argv[5])
d = json.loads((OUT / "t524.json").read_text())
V, seeds = d["voynich"], d["seeds"]
COLOR, SHAPE = {"A": SERIES[0], "B": SERIES[1]}, {"A": "circle", "B": "diamond"}

# key, title, value of a row, pass band around the Voynich value, tick format
gate = lambda k: lambda r: r[k]
rel = lambda x: lambda t: (t * (1 - x), t * (1 + x))
pc = lambda v: f"{v:.0%}"
panels = [("split", "Split share", gate("split"), rel(.25), pc), ("single", "Singletons", gate("single"), rel(.10), pc),
          ("h2c", "h2, characters (bit)", gate("h2c"), lambda t: (t - .15, t + .15), "{:.2f}".format),
          ("h2g", "h2, glyphs (bit)", gate("h2g"), lambda t: (t - .15, t + .15), "{:.2f}".format),
          ("edge", "Edge MI excess, gates.py (bit)", gate("edge"), rel(.25), "{:.2f}".format)]


def trait(k):
    value = lambda r: r["t448"][k][0] if k == "drift" else r["t448"][k]
    band = None if k == "drift" else lambda t: (t - max(.25 * abs(t), SC.FLOOR[k]), t + max(.25 * abs(t), SC.FLOOR[k]))
    fmt = {"near": pc, "oneedit": pc, "types": "{:,.0f}".format}.get(k, "{:.2f}".format)
    title = "Vocabulary drift (rho; needs p < .01)" if k == "drift" else SC.LABEL[k]
    return k, title, value, band, fmt


panels += [trait(k) for k in T448.KEYS]
W, COLS, PW, PH, TOP = 1000, 3, 328, 104, 84
svg = Svg(W)
caption(svg, 16, 28, "T524: one cipher scribe against both sections (s 2, f .15; only q differs)",
        "line = Voynich, shaded = pass band, points = five seeds; upper row A (circles), lower row B (diamonds); seeds passing at right")
print("| Panel | Voynich A | Seeds A | Voynich B | Seeds B |\n|---|---:|---:|---:|---:|")
for n, (k, title, value, band, fmt) in enumerate(panels):
    x, y = 16 + (n % COLS) * PW, TOP + (n // COLS) * PH
    vals = [value(r) for r in seeds.values()] + [value(V[L]) for L in "AB"]
    if band: vals += [e for L in "AB" for e in band(value(V[L]))]
    ticks = nice_ticks(min(vals), max(vals), 4)
    lo, hi = min(ticks[0], min(vals)), max(ticks[-1], max(vals))
    px = lambda v: x + 22 + (v - lo) / (hi - lo) * (PW - 76)
    heading = f"T448: {title}" if n >= 5 else title
    svg.text(x, y, heading, size=11, fill=INK, weight="bold")
    cells = []
    for row, L in enumerate("AB"):
        cy, t = y + 22 + row * 28, value(V[L])
        svg.text(x, cy + 4, L, size=11, fill=INK)
        if band:
            a, b = band(t)
            svg.add(f'<rect x="{px(a):.1f}" y="{cy - 10}" width="{px(b) - px(a):.1f}" height="20" rx="3" fill="{COLOR[L]}" fill-opacity="0.16"/>')
        svg.line(px(t), cy - 12, px(t), cy + 12, INK, 2)
        for i, (name, r) in enumerate((s, r) for s, r in seeds.items() if s[0] == L):
            marker(svg, SHAPE[L], px(value(r)), cy + (i - 2) * 3, COLOR[L], f"{L} seed {name[2:]}: {fmt(value(r))}; Voynich {fmt(t)}")
        rows = [r for s, r in seeds.items() if s[0] == L]
        if band: ok = sum(band(t)[0] - 1e-12 <= value(r) <= band(t)[1] + 1e-12 for r in rows)
        else: ok = sum(SC.match(k, r["t448"][k], V[L]["t448"][k]) for r in rows)
        svg.text(x + PW - 20, cy + 4, f"{ok}/5", size=11, fill=INK if ok >= 3 else WARN, anchor="end", weight="bold" if ok < 3 else "normal", tabular=True)
        cells += [fmt(t), f"{ok}/5"]
    svg.line(px(lo), y + 66, px(hi), y + 66, GRID)
    for v in ticks:
        if lo <= v <= hi: svg.text(px(v), y + 79, fmt(v), size=9, fill=INK_SOFT, anchor="middle", tabular=True)
    print(f"| {title} | " + " | ".join(cells) + " |")
body = TOP + ((len(panels) + COLS - 1) // COLS) * PH
misses = "; ".join(f"{L} median T448 misses {d['median'][L]['misses']} of 12" for L in "AB")
svg.text(16, body, f"Verdict: {d['verdict']}. {misses}.", size=12, fill=INK, weight="bold")
h = footnote(svg, ["scripts/t524_one_cipher.py", "r2, m .25, s 2 fixed order, f .15, q .50 (A) / .70 (B), seeds 550-554",
                   "plaintext: Latin Bible"], host_specs(), [], body + 14, "https://github.com/nmoinvaz/voynich-log")
(OUT / "t524.svg").write_text(svg.finish(h))
