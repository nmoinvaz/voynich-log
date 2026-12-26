"""T1832: results/t1832_forecast.md and results/t1832/t1832.svg from the solves of scripts/t1832_run.py.

Usage (from the worktree root): t1832_report.py"""
import json, statistics
from pathlib import Path

import data_graphs as G

ROOT = Path(__file__).resolve().parent.parent
OD = ROOT / "results/t1832"
CIPHERS, SEEDS, GATE = ("a", "b", "c"), (0, 1, 2), .30
NAME = dict(a="(a) plain", b="(b) k/t merged", c="(c) four shared")


def read(path):
    return json.loads(path.read_text())


def load():
    info = read(OD / "ciphers.json")["ciphers"]
    truth = {r["cipher"]: r for r in read(OD / "truth.json")}
    nulls = {(r["cipher"], r["seed"]): r for r in read(OD / "null.json")["rows"]}
    blind = {(c, s): read(OD / c / "states" / f"blind_llr_{s}.json") for c in CIPHERS for s in SEEDS}
    gibbs = read(ROOT / "results/t1814/summary.json")["ciphers"]
    gibbs = {c: gibbs[c]["modes"]["blind"]["result"]["acc"] for c in CIPHERS}
    return info, truth, nulls, blind, gibbs


def forecast(info, truth, nulls, blind, gibbs):
    accs = {c: [blind[c, s]["acc"] for s in SEEDS] for c in CIPHERS}
    med = {c: statistics.median(accs[c]) for c in CIPHERS}
    chance = info["a"]["chance"]
    md = ["# T1832 forecast: the annealer under `llr` on T1814's three Naibbe ciphers\n",
          "`solver_obj` at T1807's frozen search and letter model, `llr`, blind, seeds 0, 1 and 2. Development ciphers only. "
          "Plan and controls: `results/t1832/plan.md`, `results/t1832/README.md`.\n",
          "## Every solve\n",
          "Letters: T587's count. Gap: found objective less the truth-pinned state's, in nats; positive means the found state "
          "ranks higher. The truth-pinned state is the true-splits solve. The lattice ceiling is the share of letters in words "
          "whose true split the blind search can choose.\n",
          "| cipher | seed | letters | split match | lattice ceiling | objective | truth-pinned objective | gap | permuted-key mean |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    gaps = {c: [] for c in CIPHERS}
    for c in CIPHERS:
        ceil = {r["seed"]: r["ceiling_lattice"] for r in truth[c]["blind"]}
        pin = truth[c]["true_solve"]["objective"]
        for s in SEEDS:
            r = blind[c, s]
            gaps[c].append(r["objective"] - pin)
            md.append(f"| {NAME[c]} | {s} | {r['acc']:.4f} | {r['split_match']:.4f} | {ceil[s]:.4f} | {r['objective']:,.0f} | "
                      f"{pin:,.0f} | {gaps[c][-1]:+,.0f} | {nulls[c, s]['mean']:.4f} |")

    md += ["\n## Gate dry run\n", f"A cipher passes when the median found state reads at least {GATE:.2f} of letters.\n",
           "| cipher | seed 0 | seed 1 | seed 2 | median | gate | seeds at .30 or more |", "|---|---:|---:|---:|---:|---|---:|"]
    for c in CIPHERS:
        md.append(f"| {NAME[c]} | " + " | ".join(f"{a:.4f}" for a in accs[c]) +
                  f" | {med[c]:.4f} | {'passes' if med[c] >= GATE else 'fails'} | {sum(a >= GATE for a in accs[c])} of 3 |")
    passing = [NAME[c] for c in CIPHERS if med[c] >= GATE]
    md.append(f"\nForecast: the gate passes on {len(passing)} of 3 ciphers" + (f": {', '.join(passing)}." if passing else "."))

    md += ["\n## Strongest competitor\n", "The Gibbs decipherer's T1814 blind reads (highest joint of 48 restarts).\n",
           "| cipher | Gibbs | annealer seeds | annealer median | median less Gibbs | annealer best |",
           "|---|---:|---|---:|---:|---:|"]
    for c in CIPHERS:
        md.append(f"| {NAME[c]} | {gibbs[c]:.4f} | {', '.join(f'{a:.4f}' for a in accs[c])} | {med[c]:.4f} | "
                  f"{med[c] - gibbs[c]:+.4f} | {max(accs[c]):.4f} |")

    md += ["\n## Weakest effect\n",
           f"Chance, the share of the commonest true letter, is {chance:.4f}. Three seeds separate a read from chance when the "
           "lowest seed is above it. The smallest median read that would do so with the spread seen is chance plus "
           "(median - min).\n",
           "| cipher | annealer seeds | median | min | median less chance | smallest separable median read | separated |",
           "|---|---|---:|---:|---:|---:|---|"]
    for c in CIPHERS:
        need = chance + med[c] - min(accs[c])
        md.append(f"| {NAME[c]} | {', '.join(f'{a:.4f}' for a in accs[c])} | {med[c]:.4f} | {min(accs[c]):.4f} | "
                  f"{med[c] - chance:+.4f} | {need:.4f} | {'yes' if min(accs[c]) > chance else 'no'} |")

    md += ["\n## True splits, seed 0\n",
           "Splits fixed to the cipher's own. The commonest-letter state gives each unit its commonest true letter, rescored "
           "without a search; it decides nothing.\n",
           "| cipher | letters, searched | objective, searched | letters, commonest | objective, commonest |",
           "|---|---:|---:|---:|---:|"]
    for c in CIPHERS:
        t, k = truth[c]["true_solve"], truth[c]["common_letter"]
        md.append(f"| {NAME[c]} | {t['acc']:.4f} | {t['objective']:,.0f} | {k['acc']:.4f} | {k['objective']:,.0f} |")

    md += ["\n## Merged or shared units\n", "Letters recovered on the tokens of merged (b) or shared (c) units.\n",
           "| cipher | tokens | seed 0 | seed 1 | seed 2 | true splits |", "|---|---:|---:|---:|---:|---:|"]
    for c in ("b", "c"):
        rows = sorted(truth[c]["blind"], key=lambda r: r["seed"])
        t = truth[c]["true_solve"]
        md.append(f"| {NAME[c]} | {t['marked_tokens']:,} | " + " | ".join(f"{r['acc_marked']:.4f}" for r in rows) +
                  f" | {t['acc_marked']:.4f} |")
    md.append("\n![Letters recovered per cipher](t1832/t1832.svg)\n")
    (ROOT / "results/t1832_forecast.md").write_text("\n".join(md))
    print("\n".join(md))


def graph(info, truth, nulls, blind, gibbs):
    x, y, w, h = 70, 62, 560, 320
    svg = G.Svg(690)
    G.caption(svg, 16, 22, "T1832: the annealer under llr against the Gibbs decipherer",
              "T1814's three Naibbe ciphers; one mark per annealer seed; lines at the gate (.30) and chance (.116)")
    xmap, ymap = G.axes(svg, x, y, w, h, (0.0, 3.0), (0.0, 1.0), "cipher",
                        "letters read right (share of all true letters)", xfmt=lambda v: "", yfmt=lambda v: f"{v:.1f}")
    chance = info["a"]["chance"]
    for level, label in ((GATE, "gate .30"), (chance, "chance")):
        svg.line(x, ymap(level), x + w, ymap(level), G.INK_SOFT)
        svg.text(x + 6, ymap(level) - 5, label, size=11)
    series = [("Gibbs, blind (T1814)", G.SERIES[1], "diamond"), ("annealer, true splits", G.SERIES[2], "triangle"),
              ("annealer, blind", G.SERIES[0], "circle"), ("its key permuted", G.SERIES[-1], "square")]
    for i, c in enumerate(CIPHERS):
        svg.text(xmap(i + .5), y + h + 16, NAME[c], size=11, fill=G.INK, anchor="middle")
        G.marker(svg, series[0][2], xmap(i + .18), ymap(gibbs[c]), series[0][1], f"{NAME[c]}, Gibbs blind: {gibbs[c]:.4f}")
        t = truth[c]["true_solve"]["acc"]
        G.marker(svg, series[1][2], xmap(i + .32), ymap(t), series[1][1], f"{NAME[c]}, annealer true splits: {t:.4f}")
        for s in SEEDS:
            at = i + .52 + .14 * s
            a, null = blind[c, s]["acc"], nulls[c, s]["mean"]
            G.marker(svg, series[3][2], xmap(at), ymap(null), series[3][1], f"{NAME[c]}, seed {s}, permuted key mean: {null:.4f}")
            G.marker(svg, series[2][2], xmap(at), ymap(a), series[2][1], f"{NAME[c]}, annealer blind seed {s}: {a:.4f}")
    at = x
    for label, color, shape in series:
        G.marker(svg, shape, at, y + h + 48, color, label)
        svg.text(at + 11, y + h + 52, label, size=11, fill=G.INK)
        at += 150
    med = {c: statistics.median(blind[c, s]["acc"] for s in SEEDS) for c in CIPHERS}
    low = min(CIPHERS, key=med.get)
    i = CIPHERS.index(low)
    G.callout(svg, xmap(i + .66), ymap(blind[low, 1]["acc"]), f"lowest median {med[low]:.3f}", dx=-40, dy=56)
    G.better_hint(svg, x, y, w, h, "right", label="better")
    height = G.footnote(svg, ["scripts/t1832_run.py (solver_obj llr, temper 8, 500,000 moves x 128 restarts, order 5)",
                              "results/t1814/summary.json"], G.host_specs(), [], y + h + 78,
                        "https://github.com/nmoinvaz/voynich-log")
    (OD / "t1832.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    data = load()
    forecast(*data)
    graph(*data)
