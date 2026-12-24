"""Draw results/t1736/t1736.svg from the committed score and forecast."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import data_graphs as g  # noqa: E402

OUT = ROOT / "results" / "t1736"
WIDTH, LEFT, TOP, PLOT, ROW = 760, 70, 92, 570, 38
LO, HI = 1.0, 100.0


def load(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def main():
    score, forecast = load("score.json"), load("forecast.json")
    names = sorted(score["manuscripts"], key=lambda k: int(k[1:]))
    height = ROW * len(names)
    bottom = TOP + height
    svg = g.Svg(WIDTH)
    g.caption(svg, 16, 24, "How strongly a manuscript's pages lean in abbreviation",
              f"Mean z squared over pages, all twins of a page pooled. {score['above_own_q99']} of "
              f"{len(names)} Middle Dutch manuscripts exceed their null.")
    series = (("observed", g.SERIES[0]), ("null 99th percentile", g.SERIES[-1]),
              ("planted lean, SD .6 (median)", g.SERIES[1]),
              ("scribe and work held (diamond)", g.SERIES[2]))
    g.legend(svg, LEFT + PLOT, TOP - 14, series)
    x = g.Axis(LO, HI, LEFT, LEFT + PLOT, log=True)
    for v in (1, 2, 5, 10, 20, 50, 100):
        svg.line(x(v), TOP, x(v), bottom, g.GRID)
        svg.text(x(v), bottom + 15, str(v), size=11, anchor="middle", tabular=True)
    svg.line(LEFT, bottom, LEFT + PLOT, bottom, g.INK_SOFT)
    svg.line(LEFT, TOP, LEFT, bottom, g.INK_SOFT)
    svg.text(LEFT + PLOT / 2, bottom + 34, "mean z squared per page (log scale)", size=12, fill=g.INK,
             anchor="middle")
    middle = TOP + height / 2
    svg.add(f'<text x="20" y="{middle}" font-size="12" fill="{g.INK}" text-anchor="middle" '
            f'transform="rotate(-90 20 {middle})">manuscript</text>')
    voynich = x(score["voynich_mean_z2"])
    svg.add(f'<line x1="{voynich:.1f}" y1="{TOP}" x2="{voynich:.1f}" y2="{bottom}" stroke="{g.INK_SOFT}" '
            f'stroke-dasharray="4 4"/>')
    svg.text(voynich + 5, TOP + 11, f"Voynich {score['voynich_mean_z2']} (other cells)", size=10)
    print("manuscript  observed  null_q99  planted_median  scribe_and_work_held")
    for row, name in enumerate(names):
        cy = TOP + ROW * (row + 0.5)
        m = score["manuscripts"][name]
        values = (m["observed"], m["null_q99"], forecast[name]["planted_median"])
        held = m["not_deciding"]["scribe_and_work_held"]["observed"]
        svg.text(LEFT - 8, cy + 4, name, size=11, anchor="end")
        svg.line(LEFT, cy, LEFT + PLOT, cy, g.GRID)
        for (label, color), value in reversed(list(zip(series, values))):
            g.marker(svg, "circle", x(value), cy, color, f"{name} {label}: {value:.3f}")
        svg.text(x(values[0]), cy - 9, f"{values[0]:.2f}", size=10, fill=g.INK, anchor="middle",
                 tabular=True)
        print(f"{name:10}  {values[0]:8.3f}  {values[1]:8.3f}  {values[2]:14.3f}  {held:20.3f}")
        g.marker(svg, "diamond", x(held), cy + 9, g.SERIES[2], f"{name} scribe and work held: {held:.3f}")
        if name == "H1":
            g.callout(svg, x(held), cy + 9, f"H1 within scribe and work: {held:.2f}", dx=150, dy=14)
    g.better_hint(svg, LEFT, TOP, PLOT, height, "axis", label="lean")
    total = g.footnote(
        svg, ["scripts/t1736.py e3dd768b", "Herne manuscripts", "Voynich: T1663 IT2a"], g.host_specs(),
        ["H1, H11, H12 and H13 are mostly machine-read transcriptions"], bottom + 34, repo_url="https://github.com/nmoinvaz/voynich-log")
    (OUT / "t1736.svg").write_text(svg.finish(total), encoding="utf-8")


if __name__ == "__main__":
    main()
