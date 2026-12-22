"""T656: p of every control seed as a strip chart, and the same counts as a table on stdout. Usage: t656_graph.py RESULTSDIR"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

out = Path(sys.argv[1])
ctl = {c: [json.loads(f.read_text()) for f in sorted((out / "controls").glob(f"{c}_[0-9][0-9].json"))] for c in ("c2", "c3", "c4")}
ROWS = [("2  planted section words: S-H", "c2", "S-H", 0, "p < .01 in at least 18", lambda n: n >= 18, .01),
        ("4  planted hand words: S-X", "c4", "S-X", 0, "none (not registered)", None, .01),
        ("4  planted hand words: H-U", "c4", "H-U", 0, "none (not registered)", None, .01),
        ("3  labels shuffled: S-H", "c3", "S-H", 1, "p < .05 in at most 2", lambda n: n <= 2, .05),
        ("3  labels shuffled: S-X", "c3", "S-X", 1, "p < .05 in at most 2", lambda n: n <= 2, .05),
        ("3  labels shuffled: H-U", "c3", "H-U", 1, "p < .05 in at most 2", lambda n: n <= 2, .05)]
data = [(name, [r[gap]["p"] for r in ctl[c]], kind, bar, test, cut) for name, c, gap, kind, bar, test, cut in ROWS]

svg = D.Svg(900)
D.caption(svg, 16, 24, "The section null finds a planted section vocabulary every time; the hand null rarely finds a planted hand vocabulary",
          "One dot per seed (20 per row), ZL. Dashed lines at p = .01 and .05. Planted rows: left of the line is a detection. "
          "Shuffled rows: left of .05 is a false positive.")
x, y, w, step = 250, 84, 520, 52
h = step * len(data)
X, _ = D.axes(svg, x, y, w, h, (1e-4, 1, "log"), (0, 1), "one-sided permutation p (10,000 draws)", "control",
              xfmt=lambda v: "" if f"{v:.0e}"[0] == "2" else f"{v:g}", yfmt=lambda v: "")
svg.parts.pop()  # the rows are labeled one by one, so the y title goes
for cut in (.01, .05):
    svg.add(f'<line x1="{X(cut):.1f}" y1="{y}" x2="{X(cut):.1f}" y2="{y + h}" stroke="{D.INK}" stroke-width="1.5" stroke-dasharray="5 3"/>')
spots = {}
for k, (name, ps, kind, bar, test, cut) in enumerate(data):
    cy = y + step * (k + .5)
    n = sum(p < cut for p in ps)
    svg.text(x - 10, cy, name, size=11, fill=D.INK, anchor="end")
    svg.text(x - 10, cy + 14, f"{n} of 20 below {cut:g}", size=10, anchor="end", tabular=True)
    placed = []
    for s, p in sorted(enumerate(ps), key=lambda t: t[1]):
        px = X(max(p, 1e-4))
        dy = next((o for o in (0, -7, 7, -14, 14, -21, 21) if all(abs(px - qx) > 9 or o != qy for qx, qy in placed)), 0)
        placed.append((px, dy))
        D.marker(svg, "circle", px, cy + dy, D.SERIES[kind], f"{name}, seed {s}: p = {p:.4g}")
    spots[k] = (sorted(ps), cy)
D.better_hint(svg, x, y, w, h, "axis", label="stronger*", reverse=True)
ps, cy = spots[5]
D.callout(svg, X(ps[2]), cy, "3 of 20 under .05: control 3 fails", dx=-70, dy=-30)
ps, cy = spots[2]
D.callout(svg, X(ps[0]), cy, "1 of 20 under .01", dx=-40, dy=-20)
D.legend(svg, x + w, 66, [("planted vocabulary (power)", D.SERIES[0]), ("labels shuffled (false positives)", D.SERIES[1])])
height = D.footnote(svg, ["scripts/t656_controls.py", "ZL3b-n", "TF-IDF as T457 (scikit-learn 1.1.3)", "*stronger: smaller p"],
                    "", [], y + h + 56)
(out / "t656.svg").write_text(svg.finish(height))
print("| Control | Gap | p < .01 | p < .05 | Median p | Bar | |\n|---|---|---:|---:|---:|---|---|")
for name, ps, kind, bar, test, cut in data:
    n = sum(p < cut for p in ps)
    verdict = "" if test is None else ("pass" if test(n) else "**fail**")
    c, g = name.split(":")
    print(f"| {c.strip()} | {g.strip()} | {sum(p < .01 for p in ps)} of 20 | {sum(p < .05 for p in ps)} of 20 | "
          f"{sorted(ps)[9] / 2 + sorted(ps)[10] / 2:.4f} | {bar} | {verdict} |")
