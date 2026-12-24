"""E_end of every control comparison, from the committed CSVs.

usage: t1775_graph.py RESULTS_DIR
"""
import collections
import csv
import statistics
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
from data_graphs import (GRID, INK, SERIES, Svg, axes, callout, footnote, host_specs,  # noqa: E402
                         legend, marker)

ROW = 22


def per_draw(path):
    out = collections.defaultdict(list)
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out[r["comparison"]].append(float(r["E_end"]))
    return out


def label(name):
    if name.endswith("-even"):
        return name.split("-")[0].replace("writer", "scribe ") + " split in two", SERIES[-1]
    if name.startswith("writer"):
        return ", ".join(x.replace("writer", "scribe ") for x in name.split("~")), SERIES[2]
    return ", ".join(x.title() for x in name.split("~")), SERIES[1]


def main():
    res = Path(sys.argv[1])
    language, writers, same = ({tag: per_draw(res / f"{stem}_{tag}.csv") for tag in ("ZL", "IT")}
                               for stem in ("control_language", "writer_pairs", "control_same"))
    data = {**language["ZL"], **writers["ZL"], **same["ZL"]}
    median = {n: statistics.median(v) for n, v in data.items()}
    order = sorted(language["ZL"], key=lambda n: -median[n])
    order += sorted(writers["ZL"], key=lambda n: -median[n]) + list(same["ZL"])

    width, x, w, top, plot_h = 1040, 170, 830, 70, ROW * len(order)
    svg = Svg(width)
    svg.text(16, 24, "Share of JS carried by glyph pairs that end a word", size=15, fill=INK)
    svg.text(16, 42, "200 draws of whole pages, 57,633 glyph pairs per group. Bars span 95% of draws.", size=11)
    legend(svg, width - 16, 62, [("two languages", SERIES[1]), ("two scribes", SERIES[2]),
                                 ("one scribe", SERIES[-1])])
    before = len(svg.parts)
    xmap, _ = axes(svg, x, top, w, plot_h, (0, 0.5), (0, len(order)), "E_end: word-end share of the JS", "\u200b",
                   xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: " " * 29)
    # the row axis is categorical, so drop its gridlines
    svg.parts[before:] = [p for p in svg.parts[before:]
                          if not (GRID in p and p.split('y1="')[-1].split('"')[0]
                                  == p.split('y2="')[-1].split('"')[0])]
    points = {}
    for i, name in enumerate(order):
        text, color = label(name)
        cy = top + ROW * i + ROW / 2
        svg.text(x - 8, cy + 4, text, size=11, fill=INK, anchor="end")
        values = sorted(data[name])
        mid = median[name]
        svg.line(xmap(values[4]), cy, xmap(values[-5]), cy, color, 3)
        marker(svg, "circle", xmap(mid), cy, color, f"{text}: median E_end {mid:.4f}")
        points[name] = (xmap(mid), cy, mid)
        print(f"{text:26} E_end ZL {mid:.4f}")
    widest = max(writers["ZL"], key=median.get)
    px, py, v = points["german~dutch"]
    callout(svg, px, py, f"{v:.3f}: below the largest scribe pair in all 200 draws", dx=150, dy=-8)
    px, py, v = points[widest]
    callout(svg, px, py, f"{v:.3f}: largest scribe pair", dx=60, dy=-8)
    height = footnote(svg, ["scripts/t1775_run.py at cacf3c72", "Nuremberg Letterbooks v1, CC-BY 4.0",
                            "Latin, Italian, Spanish, Portuguese, German, Dutch Bibles",
                            "IT2a's size (57,819 pairs) reads the same"], host_specs(), [], top + plot_h + 40,
                      repo_url="https://github.com/nmoinvaz/voynich-log")
    (res / "t1775.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
