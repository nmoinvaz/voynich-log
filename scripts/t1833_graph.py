"""Traits missed and opening MI z of T535 and T1833's two arms. Usage: t1833_graph.py"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path(__file__).resolve().parent))
from data_graphs import (GRID, INK, INK_SOFT, SERIES, WARN, Svg, axes, better_hint, footnote,  # noqa: E402
                         host_specs, legend, marker)

RES = Path(__file__).resolve().parent.parent / "results/t1833"
DATA = json.loads((RES / "t1833.json").read_text())
VOID = [k for k in "56" if not DATA["pass"][k]]
ARMS = (("t535", "T535, one group", SERIES[-1], "diamond", -9),
        ("a", "arm (a): groups spell differently", SERIES[0], "circle", 0),
        ("b", "arm (b): groups also shift letters" + (" (void)" if VOID else ""), SERIES[1], "square", 9))
TRAITS = (("edge", "Edge MI excess"), ("R", "R, edge over within-word"), ("reset", "Line reset"), ("wordmi", "Word-pair MI"),
          ("near", "Near-repeat excess"), ("oneedit", "One-edit neighbors"), ("halves", "Halves MI"), ("drift", "Vocabulary drift"),
          ("types", "Types per 10k tokens"), ("MF", "End lock MF"), ("CV", "Word-length CV"), ("Rlast", "Last-sign share"))
LANGS = (("B", "Currier B"), ("A", "Currier A"))


def runs(arm, lang):
    return [x for s in range(700, 705) if "undecodable" not in (x := DATA["runs"][f"{arm}|{lang}|{s}"])]


svg = Svg(930)
svg.text(16, 24, "T1833: a scribe who changes table groups at each line, against T535", size=15, fill=INK)
svg.text(16, 42, f"Held-out seeds 700 to 704, five texts per point. Group order chosen on B seeds 690 to 692: {DATA['order']}",
         size=11)
legend(svg, 914, 66, [(label, color) for _, label, color, *_ in ARMS])

top, row, w = 100, 30, 300
h = row * len(TRAITS)
print("lang trait " + " ".join(a for a, *_ in ARMS))
for (lang, title), x in zip(LANGS, (200, 530)):
    svg.text(x, top - 10, f"{title}: traits missed", size=12, fill=INK)
    X, Y = axes(svg, x, top, w, h, (-.4, 5.4), (0, len(TRAITS)), "seeds that miss the trait (of 5)",
                "trait of T448's scorecard" if lang == "B" else "trait", xfmt=lambda v: f"{v:g}",
                yfmt=lambda v: " " * 26 if lang == "B" else "")
    for i in range(1, len(TRAITS)): svg.line(x, top + i * row, x + w, top + i * row, GRID)
    for v in (1, 3, 5):
        svg.line(X(v), top, X(v), top + h, GRID)
        svg.text(X(v), top + h + 15, str(v), size=11, anchor="middle", tabular=True)
    for i, (key, name) in enumerate(TRAITS):
        cy = top + (i + .5) * row
        if lang == "B": svg.text(x - 8, cy + 4, name, size=11, anchor="end", fill=INK_SOFT)
        counts = []
        for arm, label, color, shape, dy in ARMS:
            n = sum(key in r["misses"] for r in runs(arm, lang))
            counts.append(n)
            marker(svg, shape, X(n), cy + dy, color, f"{title}, {name}, {label}: missed in {n} seeds")
        print(lang, key, *counts)
better_hint(svg, 530, top, w, h, "axis", label="fewer", reverse=True)

top2 = top + h + 88
zmax = max(r["four"]["mi_z"] for a, *_ in ARMS for L, _ in LANGS for r in runs(a, L))
zmax = 5 * (int(max(zmax, *(DATA["voynich"][L]["four"]["mi_z"] for L, _ in LANGS)) / 5) + 1)
zmin = min(0, 5 * int(min(r["four"]["mi_z"] for a, *_ in ARMS for L, _ in LANGS for r in runs(a, L)) / 5 - 1))
h2 = 40 * len(ARMS)
print("lang arm opening_mi_z_median min max manuscript")
for (lang, title), x in zip(LANGS, (200, 530)):
    target = DATA["voynich"][lang]["four"]["mi_z"]
    svg.text(x, top2 - 24, f"{title}: opening MI z inside paragraphs", size=12, fill=INK)
    X, Y = axes(svg, x, top2, w, h2, (zmin, zmax), (0, len(ARMS)), "z against shuffled openings", "writer",
                xfmt=lambda v: f"{v:g}", yfmt=lambda v: " " * 8 if lang == "B" else "")
    svg.line(X(target), top2, X(target), top2 + h2, WARN, 2)
    svg.text(X(target), top2 - 6, f"Voynich {target:.1f}", size=11, anchor="middle", fill=INK)
    for i, (arm, label, color, shape, _) in enumerate(ARMS):
        cy = top2 + (i + .5) * 40
        if lang == "B": svg.text(x - 8, cy + 4, label.split(":")[0].split(",")[0], size=11, anchor="end", fill=INK_SOFT)
        zs = [r["four"]["mi_z"] for r in runs(arm, lang)]
        for k, v in enumerate(zs):
            marker(svg, shape, X(v), cy + 4 * (k - 2), color, f"{title}, {label}, seed {700 + k}: z {v:.1f}")
        print(lang, arm, f"{statistics.median(zs):.1f} {min(zs):.1f} {max(zs):.1f} {target:.1f}")

height = footnote(svg, ["scripts/t1833_scribe.py", "Greshko Naibbe tables", "Latin Bible, first 56,000 letters", "ZL3b page layout"],
                  host_specs(),
                  [f"arm (b) is void under the plan: control {k} failed" for k in VOID], top2 + h2 + 44, repo_url="https://github.com/nmoinvaz/voynich-log")
(RES / "t1833.svg").write_text(svg.finish(height), encoding="utf-8")
