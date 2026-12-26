"""Opening MI z and edge coupling of T535, T1833's arm (a) and T1837's scribe. Usage: t1837_graph.py"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path(__file__).resolve().parent))
from data_graphs import INK, INK_SOFT, SERIES, WARN, Svg, axes, callout, footnote, host_specs, legend, marker  # noqa: E402

RES = Path(__file__).resolve().parent.parent / "results"
OLD = json.loads((RES / "t1833/t1833.json").read_text())
NEW = json.loads((RES / "t1837/t1837.json").read_text())
ARMS = (("t535", OLD, "T535, no groups", "T535", SERIES[-1], "diamond"),
        ("a", OLD, "T1833: every word from the line's group", "every word", SERIES[0], "circle"),
        ("first", NEW, "T1837: first word only", "first word only", SERIES[1], "square"))
LANGS = (("B", "Currier B"), ("A", "Currier A"))
METRICS = (("z", "opening MI z inside paragraphs", "z against shuffled openings", lambda x: x["four"]["mi_z"],
            (-3, 17), "{:.1f}"),
           ("edge", "edge coupling", "edge MI excess (bits)", lambda x: x["t448"]["edge"], (0, .25), "{:.3f}"))


def runs(arm, data, lang):
    return [x for s in range(700, 705) if "undecodable" not in (x := data["runs"][f"{arm}|{lang}|{s}"])]


def bar(svg, x, y, h):
    svg.add(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{y + h:.1f}" stroke="{INK_SOFT}" '
            f'stroke-width="1.5" stroke-dasharray="4 3"/>')


svg = Svg(930)
svg.text(16, 24, "T1837: changing table groups only for each line's first word", size=15, fill=INK)
svg.text(16, 42, "Held-out seeds 700 to 704, one mark per text. Orange line: the manuscript. Dashed: the plan's bar for a median (z 2; .9 of T535's edge coupling).", size=11)
legend(svg, 914, 66, [(label, color) for _, _, label, _, color, _ in ARMS])

row, w, h = 44, 300, 44 * len(ARMS)
print("metric lang arm median min max manuscript bar")
for m, (key, title, xlabel, get, span, fmt) in enumerate(METRICS):
    top = 108 + m * (h + 92)
    for (lang, name), x in zip(LANGS, (200, 530)):
        target = get(OLD["voynich"][lang])
        limit = 2 if key == "z" else NEW["judged"][lang]["edge_bar"]
        svg.text(x, top - 24, f"{name}: {title}", size=12, fill=INK)
        X, Y = axes(svg, x, top, w, h, span, (0, len(ARMS)), xlabel, "writer",
                    xfmt=lambda v: f"{v:g}", yfmt=lambda v: " " * 26 if lang == "B" else "")
        bar(svg, X(limit), top, h)
        svg.line(X(target), top, X(target), top + h, WARN, 2)
        svg.text(X(target), top - 6, f"Voynich {fmt.format(target)}", size=11, anchor="middle", fill=INK)
        for i, (arm, data, label, short, color, shape) in enumerate(ARMS):
            cy = top + (i + .5) * row
            if lang == "B": svg.text(x - 8, cy + 4, short, size=11, anchor="end", fill=INK_SOFT)
            vs = [get(r) for r in runs(arm, data, lang)]
            for k, v in enumerate(vs):
                marker(svg, shape, X(v), cy + 5 * (k - 2), color, f"{name}, {label}, seed {700 + k}: {fmt.format(v)}")
            print(key, lang, arm, *(fmt.format(v) for v in (statistics.median(vs), min(vs), max(vs), target, limit)))
        if key == "edge" and lang == "A":
            v = NEW["judged"]["A"]["edge"]
            callout(svg, X(v), top + 2.5 * row, f"median {v:.3f}, bar {limit:.3f}", dx=50, dy=-24)

height = footnote(svg, ["scripts/t1837_scribe.py", "results/t1833/t1833.json", "Greshko Naibbe tables",
                        "Latin Bible, first 56,000 letters", "ZL3b page layout"],
                  host_specs(), [], 108 + h + 92 + h + 52, repo_url="https://github.com/nmoinvaz/voynich-log")
(RES / "t1837/t1837.svg").write_text(svg.finish(height), encoding="utf-8")
