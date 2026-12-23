"""Draw each closing unit's line-opening excess in B, from results/t725/observed.json."""
import json
from math import ceil, floor
from pathlib import Path

import data_graphs as G

OUT = Path(__file__).resolve().parents[1] / "results/t1102/replay"
READINGS = ("ZL3b", "IT2a", "GC2a")


def main():
    cells = json.loads((OUT / "observed.json").read_text())["cells"]
    units = {name: cells[f"{name}-B First"]["units"] for name in READINGS}
    total = {name: cells[f"{name}-B First"]["lines"] for name in READINGS}
    shown = sorted({u for v in units.values() for u, r in v.items() if r["p"] is not None},
                   key=lambda u: -units["ZL3b"][u]["openers"] + units["ZL3b"][u]["expected"])
    values = {(u, n): 100*(units[n][u]["openers"]-units[n][u]["expected"])/total[n] for u in shown for n in READINGS}
    lo, hi = floor(min(values.values()) / 2) * 2, ceil(max(values.values()) / 2) * 2
    W, L, Ri, Top, step = 900, 120, 40, 98, 34
    h = step * len(shown)

    def X(v):
        return L + (v - lo) / (hi - lo) * (W - L - Ri)

    svg = G.Svg(W)
    svg.text(16, 26, "B line openers: aiin rises most, y falls", size=16, weight="bold")
    svg.text(16, 47, "Opening words carrying each closing unit, observed minus a random word of the same line. "
                     "Hollow: not significant or untested.")
    G.legend(svg, W - Ri, 68, [(name, G.SERIES[i]) for i, name in enumerate(READINGS)])
    for v in G.nice_ticks(lo, hi):
        svg.line(X(v), Top, X(v), Top + h, G.GRID)
        svg.text(X(v), Top + h + 15, f"{v:+g}", size=11, anchor="middle", tabular=True)
    svg.line(X(0), Top, X(0), Top + h, G.INK_SOFT, 1)
    svg.text((L + W - Ri) / 2, Top + h + 32, "extra opening words (percentage points of lines)", size=12,
             anchor="middle")
    for i, u in enumerate(shown):
        y = Top + step * i + step / 2
        kind = units["ZL3b"][u]["kind"]
        svg.text(L - 9, y + 4, f"{u}  ({kind})", anchor="end", size=12)
        for j, name in enumerate(READINGS):
            r, at = units[name][u], y + 8 * (j - 1)
            v = values[u, name]
            call = r["call"] if r["call"] in ("rise", "fall") else "not significant or untested"
            title = f"{name} {u}: {v:+.2f} points, {call}"
            svg.line(X(0), at, X(v), at, G.SERIES[j], 2)
            G.marker(svg, "circle", X(v), at, G.SERIES[j], title)
            if r["call"] not in ("rise", "fall"):
                svg.parts.append(f'<circle cx="{X(v):.1f}" cy="{at:.1f}" r="2.5" fill="{G.SURFACE}"/>')
        print(u, kind, " ".join(f"{values[u, n]:+.2f}" for n in READINGS))
    height = G.footnote(svg, ["ZL3b-n, IT2a-n, GC2a-n", "t725_units.py"], G.host_specs(), [],
                        Top + h + 46, repo_url="https://github.com/nmoinvaz/voynich-log")
    (OUT / "t725.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    main()
