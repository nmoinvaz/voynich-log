"""T669: each topic gap against its null, ZL and IT2a, and the tables on stdout. Usage: t669_graph.py RESULTSDIR"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

out = Path(sys.argv[1])
S = json.loads((out / "score.json").read_text())
c3 = [json.loads(f.read_text()) for f in sorted((out / "controls").glob("c3_1[0-9][0-9][0-9].json"))]
NAMES = {"S-H": "S-H  section inside a hand", "S-X": "S-X  hand inside a section"}
rows = [(v, t) for v in ("ZL", "IT2a") for t in ("S-H", "S-X")]

svg = D.Svg(860)
D.caption(svg, 16, 24, "Within a hand, a shared section adds shared words; within a section, a shared hand adds nothing detectable",
          "Gap minus its null mean (10,000 shuffles inside language x length tercile). Gray: null mean to its 99th percentile.")
x, y, w, step = 250, 84, 480, 44
h = step * len(rows)
X, _ = D.axes(svg, x, y, w, h, (-.002, .014), (0, 1), "gap above the null mean (TF-IDF cosine)", "gap",
              xfmt=lambda v: f"{v:+.3f}" if v else "0", yfmt=lambda v: "")
svg.parts.pop()  # the rows are labeled one by one, so the y title goes
svg.line(X(0), y, X(0), y + h, D.INK_SOFT, 1.5)
spots = {}
for k, (v, t) in enumerate(rows):
    r, cy = S[v][t], y + step * (k + .5)
    q, o = r["null q99"] - r["null mean"], r["observed"] - r["null mean"]
    svg.text(x - 10, cy, f"{v}  {NAMES[t]}", size=11, fill=D.INK, anchor="end")
    svg.text(x - 10, cy + 14, f"p = {r['p']:.4f}", size=10, anchor="end", tabular=True)
    svg.line(X(0), cy, X(q), cy, D.SERIES[-1], 6)
    svg.line(X(q), cy - 8, X(q), cy + 8, D.INK_SOFT, 1.5)
    D.marker(svg, "circle", X(o), cy, D.SERIES[0 if v == "ZL" else 1],
             f"{v} {t}: observed {r['observed']:+.5f}, null mean {r['null mean']:+.5f}, 99th percentile {r['null q99']:+.5f}, p = {r['p']:.4g}")
    spots[(v, t)] = (X(o), cy)
D.callout(svg, *spots[("ZL", "S-H")], "p = .002: above the 99th percentile", dx=-30, dy=-24)
D.callout(svg, *spots[("ZL", "S-X")], "p = .15: inside the null", dx=40, dy=-14)
D.better_hint(svg, x, y, w, h, "axis", label="more shared")
D.legend(svg, x + w, 66, [("ZL3b", D.SERIES[0]), ("IT2a", D.SERIES[1]), ("null mean to 99th percentile", D.SERIES[-1])])
height = D.footnote(svg, ["scripts/t669_score.py", "scripts/t656_vocab.py", "ZL3b-n and IT2a-n", "TF-IDF as T457 (scikit-learn 1.1.3)"],
                    "", [], y + h + 56)
(out / "t669.svg").write_text(svg.finish(height))

print("| Text | S | H | X | U | S-H gap | null mean | p | S-X gap | null mean | p | Verdict |\n|---|" + "---:|" * 10 + "---|")
for v in ("ZL", "IT2a"):
    m, r = S[v]["means"], S[v]
    print(f"| {v} | " + " | ".join(f"{m[k]:.4f}" for k in "SHXU") + " | " + " | ".join(
        f"{r[t]['observed']:+.4f} | {r[t]['null mean']:+.4f} | {r[t]['p']:.4f}" for t in ("S-H", "S-X")) + f" | {r['verdict']} |")
print("\n| Gap | p < .05 | p < .01 | Median p | Bar | |\n|---|---:|---:|---:|---|---|")
for t in ("S-H", "S-X"):
    ps = sorted(r[t]["p"] for r in c3)
    n = sum(p < .05 for p in ps)
    print(f"| {t} | {n} of 200 | {sum(p < .01 for p in ps)} of 200 | {(ps[99] + ps[100]) / 2:.3f} | at most 16 | {'pass' if n <= 16 else 'fail'} |")
