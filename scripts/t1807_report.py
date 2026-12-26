"""T1807: results/t1807_forecast.md and results/t1807/t1807.svg from the solves of scripts/t1807_run.py.

Usage (from the worktree root): t1807_report.py"""
import json, statistics
from pathlib import Path

import data_graphs as G

ROOT = Path(__file__).resolve().parent.parent
OD = ROOT / "results/t1807"
NAMES, SEEDS, GATE = ("current", "llr", "chan"), (0, 1, 2), .30


def state(kind, name, seed):
    return json.loads((OD / "states" / f"{kind}_{name}_{seed}.json").read_text())


def load():
    committed = json.loads((OD / "committed.json").read_text())
    pinned = {r["seed"]: r for r in committed if r["kind"] == "pinned"}
    blind = {(n, s): state("blind", n, s) for n in NAMES for s in SEEDS}
    true = {n: state("true", n, 0) for n in NAMES}
    nulls = {(r["name"], r["seed"]): r for r in json.loads((OD / "null.json").read_text())["rows"]}
    return pinned, blind, true, nulls


def forecast(pinned, blind, true, nulls):
    accs = {n: [blind[n, s]["acc"] for s in SEEDS] for n in NAMES}
    med = {n: statistics.median(accs[n]) for n in NAMES}
    cur = accs["current"]
    md = ["# T1807 forecast: blind solves of the tune cipher under the length-fair objectives\n",
          "Development cipher T580 B seed 900 only; T844's frozen search; `solver_obj`. Plan and controls: `results/t1807/plan.md`, "
          "`results/t1807/README.md`.\n",
          "## Every solve\n",
          "Accuracy: letters right over all true letters; a letter counts only where its word's split is the true one. "
          "Gap: found objective less the truth-pinned state's under the same option, in nats; positive means the found state ranks higher.\n",
          "| objective | seed | letter accuracy | split match | objective | truth-pinned objective | gap | truth-pinned accuracy | permuted-key mean |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    gaps = {n: [] for n in NAMES}
    for n in NAMES:
        for s in SEEDS:
            r, p = blind[n, s], pinned[s]
            gaps[n].append(r["objective"] - p["terms"][n])
            md.append(f"| {n} | {s} | {r['acc']:.3f} | {r['split_match']:.3f} | {r['objective']:,.0f} | {p['terms'][n]:,.0f} | "
                      f"{gaps[n][-1]:+,.0f} | {p['acc']:.3f} | {nulls[n, s]['mean']:.3f} |")
    md += ["\n## Gate dry run\n",
           f"The decode task's gate is a median found state at {GATE:.2f} of letters or more. Seeds 0, 1 and 2.\n",
           "| objective | accuracies | median | gate | solves at .30 or more |", "|---|---|---:|---|---:|"]
    for n in NAMES:
        md.append(f"| {n} | {', '.join(f'{a:.3f}' for a in accs[n])} | {med[n]:.3f} | {'passes' if med[n] >= GATE else 'fails'} | "
                  f"{sum(a >= GATE for a in accs[n])} of 3 |")
    passing = [n for n in NAMES if med[n] >= GATE]
    md.append("\nForecast: " + (f"the gate passes under {' and '.join(passing)} on this cipher." if passing else
                                "the gate fails under every objective. A decode task with this gate and search would stop at it."))
    md += ["\n## Strongest competitor\n",
           f"`current` at the same search: {', '.join(f'{a:.3f}' for a in cur)}, median {med['current']:.3f}, range {max(cur) - min(cur):.3f}. "
           f"It prefers its found state to the truth-pinned one in {sum(g > 0 for g in gaps['current'])} of 3 seeds."]
    md += ["\n## Weakest effect\n",
           "A gain is a median less `current`'s median. Three seeds separate it when the objective's lowest seed is above `current`'s highest "
           "(1 in 20 by ranks if there is no difference). The smallest such gain, with the spreads seen, is (max - median) of `current` "
           "plus (median - min) of the objective.\n",
           "| objective | median gain over current | smallest separable gain | separated | gap positive (found above truth-pinned) |",
           "|---|---:|---:|---|---:|"]
    for n in NAMES[1:]:
        need = max(cur) - med["current"] + med[n] - min(accs[n])
        md.append(f"| {n} | {med[n] - med['current']:+.3f} | {need:.3f} | {'yes' if min(accs[n]) > max(cur) else 'no'} | "
                  f"{sum(g > 0 for g in gaps[n])} of 3 |")
    md += ["\n## True splits, seed 0\n",
           "The same search with every word's split fixed to the cipher's own, so only the key is searched.\n",
           "| objective | letter accuracy |", "|---|---:|"]
    md += [f"| {n} | {true[n]['acc']:.3f} |" for n in NAMES]
    md.append("\n![Letter accuracy per solve](t1807/t1807.svg)\n")
    (ROOT / "results/t1807_forecast.md").write_text("\n".join(md))
    print("\n".join(md))


def graph(pinned, blind, true, nulls):
    x, y, w, h = 70, 62, 560, 320
    svg = G.Svg(690)
    G.caption(svg, 16, 22, "T1807: blind solves of the tune cipher by objective",
              "T580 B; one mark per seed; the line is the decode task's gate of .30")
    xmap, ymap = G.axes(svg, x, y, w, h, (0.0, 3.0), (0.0, 1.0), "objective the search maximizes",
                        "letters read right (share of all true letters)", xfmt=lambda v: "", yfmt=lambda v: f"{v:.1f}")
    svg.line(x, ymap(GATE), x + w, ymap(GATE), G.INK_SOFT)
    svg.text(x + 6, ymap(GATE) - 5, "gate .30", size=11)
    series = [("true splits (seed 0)", G.SERIES[1], "diamond"), ("truth-pinned state", G.SERIES[2], "triangle"),
              ("blind search", G.SERIES[0], "circle"), ("its key permuted", G.SERIES[-1], "square")]
    for i, n in enumerate(NAMES):
        svg.text(xmap(i + .5), y + h + 16, n, size=11, fill=G.INK, anchor="middle")
        G.marker(svg, series[0][2], xmap(i + .14), ymap(true[n]["acc"]), series[0][1], f"{n}, true splits: {true[n]['acc']:.3f}")
        for s in SEEDS:
            at = i + .44 + .14 * s
            G.marker(svg, series[1][2], xmap(at), ymap(pinned[s]["acc"]), series[1][1], f"truth-pinned, seed {s}: {pinned[s]['acc']:.3f}")
            G.marker(svg, series[3][2], xmap(at), ymap(nulls[n, s]["mean"]), series[3][1], f"{n}, seed {s}, permuted key mean: {nulls[n, s]['mean']:.3f}")
            G.marker(svg, series[2][2], xmap(at), ymap(blind[n, s]["acc"]), series[2][1], f"{n}, seed {s}: {blind[n, s]['acc']:.3f}")
    at = x
    for label, color, shape in series:
        G.marker(svg, shape, at, y + h + 48, color, label)
        svg.text(at + 11, y + h + 52, label, size=11, fill=G.INK)
        at += 150
    medians = {n: statistics.median(blind[n, s]["acc"] for s in SEEDS) for n in NAMES}
    best = max(NAMES, key=medians.get)
    top = max(SEEDS, key=lambda s: blind[best, s]["acc"])
    G.callout(svg, xmap(NAMES.index(best) + .44 + .14 * top), ymap(blind[best, top]["acc"]),
              f"best blind median {medians[best]:.3f} ({best})", dx=20 if best != "chan" else -30, dy=-36)
    G.better_hint(svg, x, y, w, h, "right", label="better")
    height = G.footnote(svg, ["scripts/t1807_run.py (solver_obj, temper 8, 500,000 moves x 128 restarts, order 5)"], G.host_specs(), [],
                        y + h + 78, "https://github.com/nmoinvaz/voynich-log")
    (OD / "t1807.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    data = load()
    forecast(*data)
    graph(*data)
