"""Plot T286: style difference between blocks vs separation, Voynich B against the scribe models; prints the same numbers.
Usage: t286_plot.py OUT.svg"""
import re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from data_graphs import INK, SERIES, Svg, axes, better_hint, callout, caption, dodge_markers, footnote, host_specs, legend, marker  # noqa: E402

rd = Path(__file__).parent.parent / "results"
SEPS = [24 * 2 ** j for j in range(9)]
YMAX = 2.5

def rows(f, pat):
    out = []
    for ln in (rd / f).read_text().splitlines():
        c = [x.strip() for x in ln.strip("|").split("|")]
        if len(c) >= 14 and re.fullmatch(pat, c[0]): out.append([float(x) for x in c[4:13]])
    return out

def mean(rs): return [statistics.mean(r[i] for r in rs) for i in range(9)]

S = [("Voynich B", mean(rows("t286.md", r"Voynich B \(ZL, S79 loader\)")), 3),
     ("near-the-pen scribe (held-out seeds)", mean(rows("t286.md", r"test seed 1[234], L 60, v 0\.8")), 3),
     ("copies only the previous page", mean(rows("t284.md", r"v 1\.0, seed 1[123]")), 3),
     ("S79 scribe, fixed master list", mean(rows("t280.md", r"S79 v3, seed 1[123]")), 3),
     ("Voynich B, page order shuffled", mean(rows("t286.md", r"Voynich B, page order shuffled")), 3)]
COLOR = [SERIES[0], SERIES[1], SERIES[2], SERIES[3], SERIES[-1]]

print("| Text | " + " | ".join(str(s) for s in SEPS) + " |\n|---|" + "---:|" * 9)
for name, v, _ in S: print(f"| {name} | " + " | ".join(f"{x:.2f}" for x in v) + " |")

svg = Svg(900)
top = caption(svg, 16, 22, "A scribe copying near the pen, mostly from the previous page, matches the Voynich's drift",
              "How different two 24-word blocks are, by how far apart they sit. 1.0 = no more different than shuffled words. Currier B.")
legend(svg, 884, top + 4, [(n, c) for (n, _, _), c in list(zip(S, COLOR))[:3]])
legend(svg, 884, top + 22, [(n, c) for (n, _, _), c in list(zip(S, COLOR))[3:]])
top += 40
x0, y0, pw, ph = 80, top + 20, 700, 340
xm, ym = axes(svg, x0, y0, pw, ph, (20, 7000, "log"), (0.95, YMAX), "separation between blocks (words, log scale)",
              "difference vs shuffled (1 = none)", xfmt=lambda v: f"{v:,.0f}", yfmt=lambda v: f"{v:.1f}")
svg.line(x0, ym(1), x0 + pw, ym(1), INK)
pts = {}
for i, ((name, v, _), c) in enumerate(zip(S, COLOR)):
    keep = [(s, d) for s, d in zip(SEPS, v) if d <= YMAX]
    path = " ".join(f"{'M' if j == 0 else 'L'}{xm(s):.1f},{ym(d):.1f}" for j, (s, d) in enumerate(keep))
    svg.add(f'<path d="{path}" fill="none" stroke="{c}" stroke-width="{2.5 if i < 2 else 1.5}"/>'); pts[i] = {s: (xm(s), ym(d)) for s, d in keep}
for i, sp in dodge_markers(pts).items():
    name, v, _ = S[i]; vals = dict(zip(SEPS, v))
    for s, (px, py) in sp.items(): marker(svg, "circle", px, py, COLOR[i], f"{name}: {vals[s]:.2f} at {s:,} words")
pv = dict(zip(SEPS, S[2][1])); last = max(s for s in SEPS if pv[s] <= YMAX)
callout(svg, xm(last), ym(pv[last]), f"keeps climbing: {pv[6144]:.1f} at 6,144 words", dx=-210, dy=-6)
callout(svg, xm(6144), ym(S[3][1][-1]), "fixed list: no slow drift", dx=-170, dy=-34)
callout(svg, xm(1536), ym(S[1][1][6]), "tracks the Voynich", dx=-160, dy=-40)
better_hint(svg, x0, y0, pw, ph, "right", label="more different")
height = footnote(svg, ["Voynich: ZL3b-n.txt", "edits: S79 fabriquer.py", "t286_near_pen.py (L 60, v 0.8, seeds 12-14)", "t284_local.py", "t280_s79_pages.py"],
                  host_specs(), [], y0 + ph + 50)
out = Path(sys.argv[1]); out.write_text(svg.finish(height)); print(out)
