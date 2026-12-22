"""T788: each word type's lean toward v101's 7 and 6 forms in one half of the book against the other."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t788"
s = json.loads((out / "score.json").read_text())
types = s["types"]
lim = max(abs(z) for t in types for z in t["z"]) + .5

svg = g.Svg(760)
svg.text(18, 26, "A word's d form in one half of the book does not predict the other", 18, g.INK, weight="bold")
svg.text(18, 50, "Lean toward v101's 7 and 6 forms over 8, against words in the same page and context.")
svg.text(18, 68, f"One point per word type. S = {s['S']}, one-sided p = {s['p']:.3f}, "
                 f"correlation {s['correlation']}.")
box = (90, 92, 620, 440)
x, y = g.axes(svg, *box, (-lim, lim), (-lim, lim), "z in quires A, C, E, … (sd from expected)",
              "z in quires B, D, F, … (sd)", xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:g}")
svg.line(x(0), box[1], x(0), box[1] + box[3], g.INK_SOFT, 1)
svg.line(box[0], y(0), box[0] + box[2], y(0), g.INK_SOFT, 1)
svg.line(x(-lim), y(-lim), x(lim), y(lim), g.SERIES[3], 1)
svg.text(x(-.75 * lim) + 10, y(-.75 * lim) + 10, "a kept preference would follow this line", 11)
for t in types:
    g.marker(svg, "circle", x(t["z"][0]), y(t["z"][1]), g.SERIES[0],
             f"{t['word']} · z {t['z'][0]:+.2f}, {t['z'][1]:+.2f} · tokens {t['n'][0]}, {t['n'][1]}")
for word, dx, dy in (("otedy", 40, -34), ("ykedy", 40, 26)):
    t = next(t for t in types if t["word"] == word)
    g.callout(svg, x(t["z"][0]), y(t["z"][1]), word, dx=dx, dy=dy)
height = g.footnote(svg, ["GC2a-n (v101) · T442b table", "t788_forms.py · Random(788)"], g.host_specs(),
                    ["Only v101 records these forms, so there is no second transcription."], 600,
                    "https://github.com/nmoinvaz/voynich-log")
(out / "t788.svg").write_text(svg.finish(height))
print("| Word | z half A | z half B |\n|---|---:|---:|")
for t in types:
    print(f"| {t['word']} | {t['z'][0]:+.2f} | {t['z'][1]:+.2f} |")
