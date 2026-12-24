"""C of every control comparison, from the committed CSVs.

usage: t1765_graph.py RESULTS_DIR
"""
import collections
import csv
import statistics
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
from data_graphs import (GRID, INK, SERIES, Svg, axes, callout, footnote, host_specs,  # noqa: E402
                         legend, marker)

ROW = 24


def per_draw(path):
    out = collections.defaultdict(list)
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out[r["comparison"]].append(float(r["C10"]))
    return out


def label(name):
    if name == "latin~italian":
        return "Latin, Italian", SERIES[1]
    if name.endswith("-even"):
        return name.split("-")[0].replace("writer", "scribe ") + " split in two", SERIES[-1]
    return ", ".join(x.replace("writer", "scribe ") for x in name.split("~")), SERIES[2]


def main():
    res = Path(sys.argv[1])
    writers = per_draw(res / "writer_pairs.csv")
    raw = per_draw(res / "writer_pairs_raw.csv")
    data = {**per_draw(res / "control_language.csv"), **writers, **per_draw(res / "control_same.csv")}
    order = ["latin~italian"]
    order += sorted(writers, key=lambda n: -statistics.median(writers[n]))
    order += [n for n in data if n.endswith("-even")]

    width, x, w, top, plot_h = 1040, 170, 830, 70, ROW * len(order)
    svg = Svg(width)
    svg.text(16, 24, "Share of JS carried by the 10 largest glyph pairs", size=15, fill=INK)
    svg.text(16, 42, "200 draws of whole pages, 57,633 glyph pairs per group. Bars span 95% of draws. "
             "Circle: letter forms merged. Diamond: as written.", size=11)
    legend(svg, width - 16, 62, [("two languages", SERIES[1]), ("two scribes", SERIES[2]),
                                 ("one scribe", SERIES[-1])])
    before = len(svg.parts)
    xmap, _ = axes(svg, x, top, w, plot_h, (0, 0.5), (0, len(order)), "C: top-10 share of the JS", "\u200b",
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
        mid = statistics.median(values)
        svg.line(xmap(values[4]), cy, xmap(values[-5]), cy, color, 3)
        marker(svg, "circle", xmap(mid), cy, color, f"{text}: median C {mid:.4f}")
        points[name] = (xmap(mid), cy, mid)
        line = f"{text:26} C {mid:.4f}"
        if name in raw:
            m = statistics.median(raw[name])
            marker(svg, "diamond", xmap(m), cy, color, f"{text}, as written: median C {m:.4f}")
            line += f"  as written {m:.4f}"
        print(line)
    px, py, v = points["latin~italian"]
    callout(svg, px, py, f"{v:.3f}, above every scribe pair ({points[order[1]][2]:.3f} at most)",
            dx=-150, dy=-14)
    height = footnote(svg, ["scripts/t1765_run.py at d99052eb", "Nuremberg Letterbooks v1, CC-BY 4.0",
                            "Latin and Italian Bibles"], host_specs(), [], top + plot_h + 40,
                      repo_url="https://github.com/nmoinvaz/voynich-log")
    (res / "t1765.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
