"""H of each manuscript cell, its comparisons and the planted range, from score.json and gate.json."""
import json, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent))
from data_graphs import (INK_SOFT, SERIES, Svg, axes, better_hint, callout, footnote,  # noqa: E402
                         host_specs, legend, marker)

RES = Path(__file__).resolve().parent.parent / "results/t1786"
S = json.loads((RES / "score.json").read_text())
G = json.loads((RES / "gate.json").read_text())
cells = [(lang, sec, res) for lang, secs in S["languages"].items() for sec, res in secs.items()]
planted = {lang: [s["compare"]["texts"]["V"]["H"] for s in d["seeds"]] for lang, d in G["languages"].items()}

x, y, w, h = 80, 80, 740, 360
svg = Svg(880)
svg.text(16, 24, "Held-out gain over rank matching, by language and Currier section", size=15, fill="#0b0b0b")
svg.text(16, 42, "Supported needs the Voynich above every comparison by more than the restart spread.", size=11)
legend(svg, 864, 64, [("Voynich (line: restart range)", SERIES[0]), ("Timm", SERIES[1]), ("Naibbe", SERIES[2]),
                      ("planted text, 3 seeds", SERIES[3]), ("5 line shuffles", SERIES[-1])])
_, ymap = axes(svg, x, y, w, h, (0, len(cells)), (0, 3), "language and Currier section",
               "gain H (nats per adjacent pair)", xfmt=lambda v: "", yfmt=lambda v: f"{v:.1f}")
better_hint(svg, x, y, w, h, "right")

step = w / len(cells)
for i, (lang, sec, res) in enumerate(cells):
    cx, t = x + (i + .5) * step, res["texts"]
    svg.text(cx, y + h + 15, f"{lang} {sec}", size=11, anchor="middle", fill=INK_SOFT)
    v = t["V"]
    svg.line(cx - 16, ymap(min(v["H_restarts"])), cx - 16, ymap(max(v["H_restarts"])), SERIES[0], 2)
    marker(svg, "circle", cx - 16, ymap(v["H"]), SERIES[0], f"{lang} {sec}: Voynich {v['H']:+.3f}")
    for k in range(1, 6):
        marker(svg, "cross", cx - 6 + 3 * k, ymap(t[f"S{k}"]["H"]), SERIES[-1], f"{lang} {sec}: shuffle {k} {t[f'S{k}']['H']:+.3f}")
    for name, shape, color, dx in (("Timm", "square", SERIES[1], -2), ("Naibbe", "diamond", SERIES[2], -2)):
        marker(svg, shape, cx + dx, ymap(t[name]["H"]), color, f"{lang} {sec}: {name} {t[name]['H']:+.3f}")
    for k, val in enumerate(planted[lang]):
        marker(svg, "triangle", cx + 18 + 6 * k, ymap(val), SERIES[3], f"{lang} planted seed {k + 4}: {val:+.3f}")

best = [i for i, c in enumerate(cells) if c[2]["beats_all"]]
for i in best:
    lang, sec, res = cells[i]
    slack = min(m["d"] - m["spread"] for m in res["margins"].values())
    callout(svg, x + (i + .5) * step - 16, ymap(res["texts"]["V"]["H"]),
            f"only cell above all: {slack:.2f} past the spread", dx=-60, dy=-150)

print("language sec voynich timm naibbe best_shuffle planted_min")
for lang, sec, res in cells:
    t = res["texts"]
    print(f"{lang:8} {sec} {t['V']['H']:7.3f} {t['Timm']['H']:6.3f} {t['Naibbe']['H']:6.3f} "
          f"{max(t[f'S{k}']['H'] for k in range(1, 6)):6.3f} {min(planted[lang]):6.3f}")

height = footnote(svg, ["scripts/t1786_gate.py and t1786_score.py", "solver/ 73d38a1c", "Bible corpus as in score.json"],
                  host_specs(), ["planted text is the best case: a perfect word cipher with all variation merged away"],
                  y + h + 44, repo_url="https://github.com/nmoinvaz/voynich-log")
(RES / "t1786_score.svg").write_text(svg.finish(height), encoding="utf-8")
