"""T1818: letters recovered on each shared unit in the positive control, against the two bars and the trigram oracle."""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1818"
diag = json.loads((out / "diag.json").read_text())
rows = diag["units"] + [dict(diag["all"], letters="all four")]
SERIES = (("one_letter", "one letter per unit", "circle", g.SERIES[0]),
          ("stage2", "stage 2, two letters", "diamond", g.SERIES[1]),
          ("oracle", "trigram oracle, all other letters true (post hoc)", "square", g.SERIES[2]))

svg = g.Svg(760)
svg.text(18, 26, "Two letters per sign: the right pairs, but under the control's .80", 17, g.INK, weight="bold")
svg.text(18, 48, "Cipher (c), true splits, stage 2 started from the truth's one-letter key. Share of each shared unit's tokens read right.")
left, top, width, height = 70, 100, 630, 300
xmap, ymap = g.axes(svg, left, top, width, height, (0, len(rows)), (0, 1.0), "shared unit, by the two letters it writes",
                    "share of letters recovered", xfmt=lambda v: "", yfmt=lambda v: f"{v:.1f}")
for value, label in ((.8, "control bar .80"), (.5328, "check 2 bar .5328")):
    svg.add(f'<line x1="{left}" y1="{ymap(value):.1f}" x2="{left + width}" y2="{ymap(value):.1f}" stroke="{g.INK_SOFT}" '
            'stroke-width="1.5" stroke-dasharray="6 4"/>')
    svg.text(left + width - 4, ymap(value) + (14 if value < .6 else -5), label, size=11, anchor="end")
print("| Unit | Tokens | One letter | Stage 2 | Oracle |\n|---|---:|---:|---:|---:|")
for k, r in enumerate(rows):
    mid = xmap(k + .5)
    name = r["letters"] if len(r["letters"]) > 2 else " / ".join(r["letters"])
    svg.text(mid, top + height + 15, name, size=11, fill=g.INK, anchor="middle")
    for n, (key, label, shape, color) in enumerate(SERIES):
        g.marker(svg, shape, mid + (n - 1) * 22, ymap(r[key]), color, f"{name}, {label}: {r[key]:.4f} of {r['tokens']} tokens")
    svg.text(mid, ymap(r["stage2"]) + 26, f"{r['stage2']:.3f}", size=11, fill=g.INK, anchor="middle", tabular=True)
    print(f"| {name} | {r['tokens']} | {r['one_letter']:.4f} | {r['stage2']:.4f} | {r['oracle']:.4f} |")
g.better_hint(svg, left, top, width, height, "right", label="more letters")
svg.add('<text x="700" y="82" font-size="11" text-anchor="end">' + "".join(
    f'<tspan dx="{16 if i else 0}" fill="{color}" font-size="13">{mark}</tspan><tspan dx="5" fill="{g.INK}">{label}</tspan>'
    for i, (mark, (_, label, _, color)) in enumerate(zip("●◆■", SERIES))) + "</text>")
bottom = g.footnote(svg, ["gibbs_t1818, penalty 100 nats", "results/t1818/diag.json"], "one run on an Apple silicon Mac", [],
                    top + height + 40, "https://github.com/nmoinvaz/voynich-log")
(out / "t1818.svg").write_text(svg.finish(bottom))
