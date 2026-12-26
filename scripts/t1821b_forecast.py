"""T1821 part B: the forecast's numbers and graph, from the degraded keys and the decoys. Plan:
results/t1821/degrade/plan.md. Writes results/t1821/degrade/summary.json and shares.svg."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as G  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DEG, DEC = ROOT / "results/t1821/degrade", ROOT / "results/t1821/decoy"
MARGIN, CEILING = .15, .860
BLIND = {"T1801 clean seed 5": 90.78, "T1810 clean": 90.73, "T1810 noisy": 73.31}


def rows(path):
    return [json.loads(x) for x in path.read_text().splitlines()]


def summarize():
    keys, runs = rows(DEG / "degrade.jsonl"), rows(DEC / "runs.jsonl")
    kept = [r for r in runs if r["kept"]]
    best = max(kept, key=lambda r: r["share"])
    blind = {r["name"]: r["share"] for r in keys if r["kind"] == "blind reading"}
    control = blind["T1801 clean seed 5"]
    levels = []
    for level in (50, 60, 70, 80, 90, 100):
        got = sorted((r for r in keys if r.get("level") == level), key=lambda r: r["seed"] or 0)
        shares = [r["share"] for r in got]
        levels.append(dict(level=level, shares=shares, mean=sum(shares) / len(shares),
                           margins=[s - best["share"] for s in shares], weakest=min(shares) - best["share"],
                           of_ceiling=min(shares) / CEILING, screen=min(shares) - best["share"] >= MARGIN,
                           half_control=min(shares) >= control / 2, half_ceiling=min(shares) >= CEILING / 2))

    def lowest(name):
        out = None
        for row in reversed(levels):
            if not row[name]:
                break
            out = row["level"]
        return out

    def crossing(bar):
        for a, b in zip(levels, levels[1:]):
            if a["mean"] < bar <= b["mean"]:
                return a["level"] + (b["level"] - a["level"]) * (bar - a["mean"]) / (b["mean"] - a["mean"])
        return None

    true, ninety = levels[-1], levels[-2]
    verdict = "refuted" if not true["screen"] else "supported" if ninety["screen"] else "mixed"
    return dict(verdict=verdict, best_decoy=best, decoys=kept,
                best_decoy_joint_per_unit={a: max(r["joint_per_unit"] for r in kept if r["arm"] == a) for a in ("shuffle", "timm")},
                control_share=control, ceiling=CEILING, levels=levels,
                lowest=dict(screen=lowest("screen"), half_control=lowest("half_control"), half_ceiling=lowest("half_ceiling")),
                crossing=dict(screen=crossing(best["share"] + MARGIN), half_control=crossing(control / 2), half_ceiling=crossing(CEILING / 2))), keys


def graph(summary, keys):
    svg = G.Svg(760)
    y = G.caption(svg, 16, 24, "Lexicon share against letters read right, T580 tune cipher",
                  "Keys degraded at random (seeds 1 to 3), blind readings, and the best decoy")
    x0, y0, w, h = 70, y, 500, 320
    xm, ym = G.axes(svg, x0, y0, w, h, (45, 102), (0, 1), "letters read right (%)", "lexicon share of 3+ letter tokens")
    decoy = summary["best_decoy"]["share"]
    for value, label in ((CEILING, "reader ceiling .860"), (CEILING / 2, "half the ceiling"),
                         (decoy + MARGIN, "best decoy + .15"), (decoy, "best decoy")):
        svg.line(x0, ym(value), x0 + w, ym(value), G.INK_SOFT)
        svg.text(x0 + w + 6, ym(value) + 4, f"{label}" + (f" {value:.3f}" if "ceiling .860" not in label else ""), size=10)
    for r in keys:
        if r["kind"] == "blind reading":
            G.marker(svg, "square", xm(BLIND[r["name"]]), ym(r["share"]), G.SERIES[1], f"{r['name']}: {r['share']:.3f}")
        else:
            G.marker(svg, "circle", xm(100 * r["letters_right"]), ym(r["share"]), G.SERIES[0],
                     f"level {r['level']} seed {r['seed']}: {r['share']:.3f}")
    G.legend(svg, x0 + w, y0 + 12, [("degraded key", G.SERIES[0]), ("blind reading", G.SERIES[1])])
    height = G.footnote(svg, ["scripts/t1821b_forecast.py", "gibbs_t1801, T1820 scorer at main 01d60257"], "",
                        [], y0 + h + 40)
    (DEG / "shares.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    summary, keys = summarize()
    (DEG / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    graph(summary, keys)
    print(json.dumps({k: v for k, v in summary.items() if k != "decoys"}, indent=1))
