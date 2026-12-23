"""T1123: graph of drift rho under 20 hash seeds, with T452's and the replay's values.
Usage: t1123_graph.py, from anywhere. Writes results/t1123/drift-seeds.svg."""
import csv, json, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as G  # noqa: E402

root = Path(__file__).resolve().parent.parent
out = root / "results/t1123"
rows = list(csv.DictReader(open(out / "hashseed.csv")))
keys = list(dict.fromkeys(r["text"] for r in rows))
seeds, fixed = {k: {} for k in keys}, {}
for r in rows:
    if r["mode"] == "committed": seeds[r["text"]][int(r["hash_seed"])] = float(r["rho"])
    else: fixed[r["text"]] = float(r["rho"])
runs = [json.loads((root / p / "cache_452_Base.json").read_text()) for p in ("results/t452", "results/t1123/replay")]

W, x0, x1, top, rowh = 760, 100, 724, 88, 34
dev = lambda k, v: (v - fixed[k]) * 1000
all_dev = [dev(k, v) for k in keys for v in seeds[k].values()]
all_dev += [dev(k, d[k.split("/")[0]][k.split("/")[1]]["drift"][0]) for d in runs for k in keys]
step = G.nice_step(max(all_dev) - min(all_dev), 8)
lo, hi = (min(all_dev) // step) * step, -(-max(all_dev) // step) * step
X = G.Axis(lo, hi, x0, x1)
bottom = top + rowh * len(keys)

s = G.Svg(W)
G.caption(s, 16, 26, "drift rho moves with Python's hash seed",
          "Distance from the value with sorted keys, which is the same at every seed. T452 reports rho to 2 decimals.")
items = [("20 hash seeds", "circle", G.SERIES[-1]), ("T452", "diamond", G.SERIES[0]), ("T1123 replay", "square", G.SERIES[1])]
lx = 22
for label, shape, color in items:
    G.marker(s, shape, lx, 64, color, label); s.text(lx + 10, 68, label, size=11, fill=G.INK)
    lx += G.text_width(label, 11) + 34
for v in X.ticks():
    s.line(X(v), top, X(v), bottom, G.INK_SOFT if abs(v) < 1e-9 else G.GRID)
    s.text(X(v), bottom + 15, f"{v:+.1f}" if abs(v) > 1e-9 else "0", size=11, anchor="middle", tabular=True)
s.line(x0, bottom, x1, bottom, G.INK_SOFT)
print(f"{'text/layout':10} {'T452':>7} {'replay':>7} {'seed min':>9} {'seed max':>9}  (rho - sorted, x0.001)")
for i, k in enumerate(keys):
    y = top + rowh * (i + .5)
    s.line(x0, y, x1, y, G.GRID)
    s.text(x0 - 10, y + 4, k.replace("/", " "), size=11, anchor="end", fill=G.INK)
    for seed, v in sorted(seeds[k].items()):
        G.marker(s, "circle", X(dev(k, v)), y, G.SERIES[-1], f"{k} hash seed {seed}: {v:.6f}")
    got = []
    for (label, shape, color), d, dy in zip(items[1:], runs, (-7, 7)):
        t, L = k.split("/"); v = d[t][L]["drift"][0]; got.append(dev(k, v))
        G.marker(s, shape, X(dev(k, v)), y + dy, color, f"{k} {label}: {v:.6f}")
    sd = [dev(k, v) for v in seeds[k].values()]
    print(f"{k:10} {got[0]:+7.3f} {got[1]:+7.3f} {min(sd):+9.3f} {max(sd):+9.3f}")
s.text((x0 + x1) / 2, bottom + 34, "drift rho minus sorted-keys rho (thousandths)", size=12, fill=G.INK, anchor="middle")
height = G.footnote(s, ["T452 45c57fd6", "t1123_hashseed.py"], G.host_specs(), [],
                    bottom + 40, "github.com/nmoinvaz/voynich-log")
(out / "drift-seeds.svg").write_text(s.finish(height))
