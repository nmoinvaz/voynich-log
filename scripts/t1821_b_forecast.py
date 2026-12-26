"""T1821 part B: the forecast's numbers and graph, from the degraded keys and the decoys. Plan:
results/t1821/degrade/plan.md. Writes results/t1821/degrade/summary.json and shares.svg."""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as G  # noqa: E402
import t1821_score as S  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DEG, DEC = ROOT / "results/t1821/degrade", ROOT / "results/t1821/decoy"
MARGIN, CEILING, FLOOR = .15, .860, .8
PART_A = "e771794b"  # part A's pushed transfer, on runs/i1429-t1821a
BLIND = {"T1801 clean seed 5": 90.78, "T1810 clean": 90.73, "T1810 noisy": 73.31}


def rows(path):
    return [json.loads(x) for x in path.read_text().splitlines()]


def part_a(name):
    return subprocess.run(["git", "-C", str(ROOT), "show", f"{PART_A}:results/t1821/{name}"], capture_output=True, check=True,
                          text=True).stdout


def confirmation(levels, decoy):
    """r is the held-out lexicon share over the fit share of part A's kept key; a decoy's share is taken unchanged."""
    state = dict(x.split(" ", 1) for x in part_a("apply/states/fit_kept.txt").splitlines())
    held = "".join(part_a("apply/heldout_letters.txt").split())
    scorer = S.Scorer(Path.home() / "Source/voynich-log/dl/bible", Path.home() / "Source/voynich-log/dl")
    fit, out = scorer.share(state["letters"]), scorer.share(held)
    r = out["share"] / fit["share"]
    transfer = json.loads(part_a("transfer.json"))
    caught = [dict(level=x["level"], weakest=min(x["shares"]) * r - decoy, passes=r >= FLOOR and min(x["shares"]) * r - decoy >= MARGIN)
              for x in levels]
    lowest = None
    for row in reversed(caught):
        if not row["passes"]:
            break
        lowest = row["level"]
    return dict(part_a_commit=PART_A, fit=fit, held=out, r=r, letters_ratio=transfer["kept"]["ratio"], levels=caught, lowest=lowest)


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
    return dict(verdict=verdict, confirmation=confirmation(levels, best["share"]), best_decoy=best, decoys=kept,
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
    for value, label in ((CEILING, "reader ceiling .860"), (decoy + MARGIN, f"best decoy + .15: {decoy + MARGIN:.3f}"),
                         (CEILING / 2, ""), (decoy, f"best decoy: {decoy:.3f}")):
        svg.line(x0, ym(value), x0 + w, ym(value), G.INK_SOFT)
        if label:
            svg.text(x0 + w + 6, ym(value) + 4, label, size=10)
    svg.text(x0 + w + 6, ym(CEILING / 2) + 18, f"half the ceiling: {CEILING / 2:.3f}", size=10)
    for r in keys:
        if r["kind"] == "blind reading":
            G.marker(svg, "square", xm(BLIND[r["name"]]), ym(r["share"]), G.SERIES[1], f"{r['name']}: {r['share']:.3f}")
        else:
            G.marker(svg, "circle", xm(100 * r["letters_right"]), ym(r["share"]), G.SERIES[0],
                     f"level {r['level']} seed {r['seed']}: {r['share']:.3f}")
    lowest = next(x for x in summary["levels"] if x["level"] == summary["lowest"]["screen"])
    G.callout(svg, xm(lowest["level"]), ym(min(lowest["shares"])), "lowest level caught", dx=30, dy=-16)
    G.legend(svg, x0 + 260, y0 + 12, [("degraded key", G.SERIES[0]), ("blind reading", G.SERIES[1])])
    height = G.footnote(svg, ["scripts/t1821_b_forecast.py", "gibbs_t1801, T1820 scorer at main 01d60257"], "",
                        [], y0 + h + 40, "https://github.com/nmoinvaz/voynich-log")
    (DEG / "shares.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    summary, keys = summarize()
    (DEG / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    graph(summary, keys)
    print(json.dumps({k: v for k, v in summary.items() if k != "decoys"}, indent=1))
