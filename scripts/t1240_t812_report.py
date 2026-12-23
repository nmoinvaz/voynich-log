"""T812: gate tables and the plant count figure from the gate files."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1240/replay"
CELLS = [(r, l) for r in ("ZL3b", "IT2a") for l in "AB"]
G = {c: json.loads((out / f"gate_{c[0]}_{c[1]}_base.json").read_text()) for c in CELLS}
md = ["Gates (seed 812, 200 shuffle and 200 Euler bases, 20 plants; 16 of 20 needed)\n",
      "| Reading | Lang | Pages | Tokens | Gate 1 end plant G / D sign | Gate 1 open plant G / D sign | Gate 2 G at null / D inside | Gate 3 Bible, Pliny lead | Gate 1 | Gate 2 | Gate 3 |",
      "|---|---|---:|---:|---|---|---|---|---|---|---|"]
for c in CELLS:
    r = G[c]; p = r["plants"]; L = r["latin"]
    md.append(f"| {c[0]} | {c[1]} | {r['pages']} | {r['tokens']} | {p['end']['G_above_bar']} / {p['end']['D_sign']} | {p['open']['G_above_bar']} / {p['open']['D_sign']} | "
              f"{p['reuse']['G_at_null']} / {p['reuse']['D_inside']} | {L['bible']['lead']}, {L['pliny']['lead']} | {'pass' if r['gate1'] else 'FAIL'} | {'pass' if r['gate2'] else 'FAIL'} | {'pass' if r['gate3'] else 'FAIL'} |")
md += ["\nShuffle null of D (5th, median, 95th percentile), Euler reference mean, and plant means\n",
       "| Reading | Lang | D 5th | D median | D 95th | Euler D mean | End plant D mean | Open plant D mean | Reuse plant D mean | Raw sign end D>0 / open D<0 |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
for c in CELLS:
    r = G[c]; n = r["null"]; p = r["plants"]
    md.append(f"| {c[0]} | {c[1]} | {n['D_lo']:.3f} | {n['D_med']:.3f} | {n['D_hi']:.3f} | {r['reuse_null']['D_mean']:.3f} | {p['end']['D_mean']:.3f} | {p['open']['D_mean']:.3f} | {p['reuse']['D_mean']:.3f} | {p['end']['D_raw_sign']} / {p['open']['D_raw_sign']} |")
md += ["\nLatin pours (D against the shuffle 5th percentile of the poured layout; lead = D below it)\n", "| Reading | Lang | Text | Tokens | D | D 5th | Lead | Raw D < 0 |", "|---|---|---|---:|---:|---:|---|---|"]
for c in CELLS:
    for t, v in G[c]["latin"].items(): md.append(f"| {c[0]} | {c[1]} | {t} | {v['tokens']} | {v['D']:.3f} | {v['D_lo']:.3f} | {v['lead']} | {v['raw_lead']} |")
(out / "tables.md").write_text("\n".join(md) + "\n"); print("\n".join(md))

TESTS = [("end plant, D sign", lambda p: p["end"]["D_sign"]), ("open plant, D sign", lambda p: p["open"]["D_sign"]),
         ("reuse plant, G at null", lambda p: p["reuse"]["G_at_null"]), ("reuse plant, D inside", lambda p: p["reuse"]["D_inside"])]
svg = g.Svg(900)
svg.text(18, 26, "T812 gates: A fails the end plant, every cell fails the reuse plant", 17, g.INK, weight="bold")
svg.text(18, 48, "Seed 812. Plants out of 20 passing each test; the bar is 16. Gate 1 needs the two sign rows, gate 2 the two reuse rows.")
bx, by, bw, bh = 150, 80, 700, 300
xm, ym = g.axes(svg, bx, by, bw, bh, (0, 20), (0, len(TESTS) + .5), "plants out of 20 passing", "test", xfmt=lambda v: f"{v:.0f}", yfmt=lambda v: "")
svg.line(xm(16), by, xm(16), by + bh, g.INK, 1); svg.text(xm(16) + 4, by + 12, "16 needed", 11, g.INK)
for i, (name, fn) in enumerate(TESTS):
    y = len(TESTS) - i
    svg.text(bx - 8, ym(y) + 4, name, 12, g.INK, anchor="end")
    for j, c in enumerate(CELLS):
        v = fn(G[c]["plants"]); g.marker(svg, ["circle", "square", "diamond", "triangle"][j], xm(v) + (j - 1.5) * 0, ym(y + (j - 1.5) * .12), g.SERIES[j], f"{c[0]} {c[1]}: {name}: {v}")
g.legend(svg, bx + bw, by - 10, [(f"{c[0]} {c[1]}", g.SERIES[j]) for j, c in enumerate(CELLS)])
height = g.footnote(svg, ["ZL3b-n · IT2a-n paragraph pages", "t812_far.py gate · seed 812"], g.host_specs(),
                    ["The observed D was never computed in the formal run. A pilot (seed 8120) printed it; see the README."], by + bh + 52, "https://github.com/nmoinvaz/voynich-log")
(out / "t812.svg").write_text(svg.finish(height))
