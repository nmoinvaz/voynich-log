"""R and raw JS of every comparison, from the committed CSVs.

usage: t1762_graph.py RESULTS_DIR
"""
import collections
import csv
import statistics
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
from data_graphs import (GRID, INK, SERIES, Svg, axes, better_hint, callout, caption,  # noqa: E402
                         footnote, host_specs, legend, marker)

ROW = 24


def per_draw(path):
    out = collections.defaultdict(list)
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out[r["comparison"]].append((float(r["R"]), float(r["js_between"])))
    return out


def label(name):
    if name == "A~B":
        return "Currier A, B", SERIES[0]
    if name == "latin~italian":
        return "Latin, Italian", SERIES[1]
    if name.endswith("-even"):
        return name.split("-")[0].replace("writer", "scribe ") + " split in two", SERIES[-1]
    return ", ".join(x.replace("writer", "scribe ") for x in name.split("~")), SERIES[2]


def band(values):
    v = sorted(values)
    return v[4], v[-5]


def main():
    res = Path(sys.argv[1])
    writers = per_draw(res / "writer_pairs.csv")
    data = {**per_draw(res / "voynich.csv"), **per_draw(res / "control_language.csv"), **writers,
            **per_draw(res / "control_same.csv")}
    with open(res / "spread_voynich.csv", encoding="utf-8") as f:
        merged = {r["comparison"]: (float(r["R_median"]), float(r["js_between_mean"]))
                  for r in csv.DictReader(f) if r["set"] == "merged"}
    order = ["A~B", "latin~italian"]
    order += sorted(writers, key=lambda n: -statistics.median(r for r, _ in writers[n]))
    order += [n for n in data if n.endswith("-even")]

    width, top, plot_h = 1040, 92, ROW * len(order)
    svg = Svg(width)
    svg.text(16, 24, "Currier A and B against pairs of Nuremberg council scribes", size=15, fill=INK)
    svg.text(16, 42, "200 draws of whole pages, 57,633 glyph pairs per group. Bars span 95% of draws. "
             "Circle: as written. Diamond: long s, tailed z and dotless i merged.", size=11)
    legend(svg, width - 16, 24, [("Voynich", SERIES[0]), ("two languages", SERIES[1]),
                                 ("two scribes", SERIES[2]), ("one scribe", SERIES[-1])])
    panels = [
        (150, 390, 0, "R median", "R = JS between / mean JS between halves", (0, 30), lambda v: f"{v:g}",
         "Deciding: R", "distance in units of each group's own noise"),
        (580, 370, 1, "mean JS", "JS of glyph pairs between the two (bits)", (0, 0.2), lambda v: f"{v:.2f}",
         "Not deciding: raw JS", "the same draws, without the halves in the denominator"),
    ]
    for x, w, field, stat, xlabel, xrange, xfmt, title, sub in panels:
        caption(svg, x, 68, title, sub)
        y = top + 20
        before = len(svg.parts)
        xmap, _ = axes(svg, x, y, w, plot_h, xrange, (0, len(order)), xlabel,
                       "comparison" if field == 0 else "\u200b", xfmt=xfmt, yfmt=lambda v: " " * 29)
        # the row axis is categorical, so drop its gridlines
        svg.parts[before:] = [p for p in svg.parts[before:]
                              if not (GRID in p and p.split('y1="')[-1].split('"')[0]
                                      == p.split('y2="')[-1].split('"')[0])]
        points = {}
        for i, name in enumerate(order):
            text, color = label(name)
            cy = y + ROW * i + ROW / 2
            if field == 0:
                svg.text(x - 8, cy + 4, text, size=11, fill=INK, anchor="end")
            values = [v[field] for v in data[name]]
            mid = (statistics.median if field == 0 else statistics.fmean)(values)
            lo, hi = band(values)
            svg.line(xmap(lo), cy, xmap(hi), cy, color, 3)
            marker(svg, "circle", xmap(mid), cy, color, f"{text}: {stat} {mid:.4f}")
            if name in merged:
                m = merged[name][field]
                marker(svg, "diamond", xmap(m), cy, color, f"{text}, forms merged: {stat} {m:.4f}")
            points[name] = (xmap(mid), cy, mid)
        if field == 0:
            top_pair = max(writers, key=lambda n: points[n][2])
            px, py, v = points["A~B"]
            callout(svg, px, py, f"{v:.1f}; best scribe pair {points[top_pair][2]:.1f}", dx=40, dy=34)
        else:
            px, py, v = points["writer9~writer2"]
            callout(svg, px, py, f"{v:.3f}, above A, B at {points['A~B'][2]:.3f}", dx=46, dy=22)
            better_hint(svg, x, y, w, plot_h, "axis", label="differ more")
    for name in order:
        print(f"{label(name)[0]:24} R {statistics.median(r for r, _ in data[name]):7.2f}  "
              f"JS {statistics.fmean(j for _, j in data[name]):.4f}  merged "
              + (f"R {merged[name][0]:.2f} JS {merged[name][1]:.4f}" if name in merged else "-"))
    height = footnote(svg, ["scripts/t1762_run.py at 628c11bb", "Nuremberg Letterbooks v1, CC-BY 4.0",
                            "ZL3b"], host_specs(), [], top + 20 + plot_h + 40,
                      repo_url="https://github.com/nmoinvaz/voynich-log")
    (res / "t1762.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
