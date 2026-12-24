"""Draw results/t1759/t1759.svg from the committed score."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import data_graphs as g  # noqa: E402

OUT = ROOT / "results" / "t1759"
WIDTH, LEFT, TOP, PLOT, HEIGHT = 880, 76, 92, 760, 360
LAGS = (1, 2, 3, 4, 5)


def series_of(data):
    """(name, color, shape, rho at each lag)."""
    side = data["not_deciding"]

    def rho(curve):
        return [curve[str(k)]["rho"] for k in LAGS]

    return [("scribe-and-work blocks (decides)", g.SERIES[0], "circle", rho(data["lag_curve"])),
            ("without H1", g.SERIES[1], "square", rho(side["without_H1"])),
            ("whole manuscripts as blocks", g.SERIES[2], "diamond", rho(side["whole_manuscript_blocks"])),
            ("lag-one value to the power k", g.SERIES[-1], "triangle",
             [data["lag_curve"][str(k)]["lag_one_rho_to_the_k"] for k in LAGS])]


def main():
    data = json.loads((OUT / "score.json").read_text(encoding="utf-8"))
    series = series_of(data)
    q99 = [data["lag_curve"][str(k)]["rho_null_q99"] for k in LAGS]
    low = min(0, *(v for *_, values in series for v in values))
    high = max(v for *_, values in series for v in values)
    step = 0.1
    low, high = step * (low // step), step * (high // step + 2)

    svg = g.Svg(WIDTH)
    g.caption(svg, 16, 24, "How far along the book does a scribe's page lean reach?",
              "Correlation of page z, less its block's mean, over pages k turns apart, minus the median "
              "of shuffled page orders.")
    g.legend(svg, WIDTH - 16, TOP - 22, [(name, color) for name, color, *_ in series])
    x, y = g.axes(svg, LEFT, TOP, PLOT, HEIGHT, (0.7, 5.3), (low, high),
                  "pages apart, k (page turns)", "likeness of the pair (rho)",
                  xfmt=lambda v: f"{v:g}" if v == int(v) else "", yfmt=lambda v: f"{v:.1f}")
    svg.line(LEFT, y(0), LEFT + PLOT, y(0), g.INK_SOFT)
    path = " ".join(f"{x(k):.1f},{y(v):.1f}" for k, v in zip(LAGS, q99))
    svg.add(f'<polyline points="{path}" fill="none" stroke="{g.INK_SOFT}" stroke-width="1" '
            f'stroke-dasharray="4 4"/>')
    svg.text(x(5) + 8, y(q99[-1]) - 6, "null q99", size=11, fill=g.INK, anchor="end")

    print(f"{'series':34}" + "".join(f"{'lag ' + str(k):>9}" for k in LAGS))
    for name, color, shape, values in series:
        points = " ".join(f"{x(k):.1f},{y(v):.1f}" for k, v in zip(LAGS, values))
        svg.add(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2"/>')
        print(f"{name:34}" + "".join(f"{v:9.3f}" for v in values))
    placed = g.dodge_markers({i: {k: (x(k), y(v)) for k, v in zip(LAGS, values)}
                              for i, (*_, values) in enumerate(series)})
    for i, (name, color, shape, values) in enumerate(series):
        for k, v in zip(LAGS, values):
            g.marker(svg, shape, *placed[i][k], color, f"{name}, lag {k}: {v:.3f}")
    print(f"{'null q99 (blocks)':34}" + "".join(f"{v:9.3f}" for v in q99))

    two = data["lag_curve"]["2"]
    g.callout(svg, x(2), y(two["rho"]), f"lag two: {two['rho']:.3f}, p {two['p']:.4f}", dx=40, dy=-40)
    g.better_hint(svg, LEFT, TOP, PLOT, HEIGHT, "inside", label="alike")
    total = g.footnote(svg, ["scripts/t1759_lag.py 327485d1", "Herne and Berlin manuscripts, as T1752"],
                       g.host_specs(), ["Most Herne pages are machine readings"],
                       TOP + HEIGHT + 40, repo_url="https://github.com/nmoinvaz/voynich-log")
    (OUT / "t1759.svg").write_text(svg.finish(total), encoding="utf-8")


if __name__ == "__main__":
    main()
