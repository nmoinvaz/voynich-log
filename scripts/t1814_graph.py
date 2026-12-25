"""T1814: letters recovered by every restart on the three ciphers, against each cipher's one-letter ceiling."""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1814"
rows = [json.loads(line) for line in (out / "restarts.jsonl").read_text().splitlines()]
summary = json.loads((out / "summary.json").read_text())
CIPHERS = (("a", "(a) plain"), ("b", "(b) k and t merged"), ("c", "(c) four shared units"))
MODES = (("blind", "circle", g.SERIES[0], -28, 2.6), ("true", "square", g.SERIES[1], 66, 3.6))
SHARED = g.SERIES[2]

svg = g.Svg(760)
svg.text(18, 26, "The decipherer reads all three ciphers blind", 17, g.INK, weight="bold")
svg.text(18, 48, "One dot per restart, 48 blind and 12 with true splits. Each cell's result, its highest joint, is in the top cluster.")
svg.text(18, 66, "Dashed: the most a one-letter key can reach on that cipher. Diamonds: the merged or shared units only.")
left, top, width, height = 70, 118, 630, 330
xmap, ymap = g.axes(svg, left, top, width, height, (0, 3), (0, 1.08), "cipher, 23,000 words of Latin", "share of letters recovered",
                    xfmt=lambda v: "", yfmt=lambda v: f"{v:.1f}")


def dashed(x0, x1, y, color):
    svg.add(f'<line x1="{x0:.1f}" y1="{y:.1f}" x2="{x1:.1f}" y2="{y:.1f}" stroke="{color}" stroke-width="1.5" stroke-dasharray="6 4"/>')


chance = summary["ciphers"]["a"]["chance"]
dashed(left, left + width, ymap(chance), g.INK_SOFT)
svg.text(left + width - 4, ymap(chance) - 5, f"chance {chance:.3f}", size=11, anchor="end")
for k, (c, label) in enumerate(CIPHERS):
    entry, mid = summary["ciphers"][c], xmap(k + .5)
    svg.text(mid, top + height + 15, label, size=11, fill=g.INK, anchor="middle")
    dashed(mid - 95, mid + 95, ymap(entry["ceiling"]), g.INK)
    svg.text(mid, ymap(entry["ceiling"]) - 6, f"ceiling {entry['ceiling']:.3f}", size=11, fill=g.INK, anchor="middle", tabular=True)
    for mode, shape, color, shift, step in MODES:
        mine = [r for r in rows if r["cipher"] == c and r["mode"] == mode]
        for r in mine:
            x = mid + shift + (r["restart"] - (len(mine) - 1) / 2) * step
            g.marker(svg, shape, x, ymap(r["acc"]), color,
                     f"{label}, {mode} restart {r['restart']}: {r['acc']:.4f} recovered, joint {r['joint']:,.1f}")
    if entry["ceiling_marked"]:
        best = entry["modes"]["blind"]["result"]
        y, most = ymap(best["acc_marked"]), ymap(entry["ceiling_marked"])
        dashed(mid - 16, mid + 16, most, SHARED)
        g.marker(svg, "diamond", mid, y, SHARED, f"{label}, blind result, merged or shared tokens: {best['acc_marked']:.4f}")
        svg.text(mid, y + 22, f"{best['acc_marked']:.3f} of {entry['ceiling_marked']:.3f}", size=11, fill=g.INK, anchor="middle", tabular=True)
g.better_hint(svg, left, top, width, height, "right", label="more letters")
svg.add(f'<text x="{left + width}" y="100" font-size="11" text-anchor="end">' + "".join(
    f'<tspan dx="{16 if i else 0}" fill="{color}" font-size="13">{mark}</tspan><tspan dx="5" fill="{g.INK}">{text}</tspan>'
    for i, (mark, color, text) in enumerate((("●", g.SERIES[0], "blind splits"), ("■", g.SERIES[1], "true splits"),
                                             ("◆", SHARED, "merged or shared units, blind result")))) + "</text>")
bottom = g.footnote(svg, ["gibbs_t1801 at e14541c1, round 2 settings", "results/t1814/restarts.jsonl"],
                    "solves on 8-core AMD EPYC Linux sprites", [], top + height + 40, "https://github.com/nmoinvaz/voynich-log")
(out / "t1814.svg").write_text(svg.finish(bottom))
print("| Cipher | Mode | Restart | Joint | Letters | Merged or shared |\n|---|---|---:|---:|---:|---:|")
for r in rows:
    print(f"| {r['cipher']} | {r['mode']} | {r['restart']} | {r['joint']:,.1f} | {r['acc']:.4f} | "
          + (f"{r['acc_marked']:.4f} |" if "acc_marked" in r else "- |"))
