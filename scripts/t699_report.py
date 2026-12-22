"""T699 tables, verdict and graph from results/t699/runs. Plan: results/t699/plan.md.
Usage: t699_report.py REPO BIBLES WORK DL"""
import json, sys
from pathlib import Path
from statistics import median
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t448_abbreviated_latin as T448  # noqa: E402
import data_graphs as g  # noqa: E402

RES = HERE.parent / "results"
ROOT, SEEDS, ARMS = RES / "t699", range(980, 985), (0, 50, 100)
BAND, REACH, IT2A = (-.294, -.196), -.15, -.352
SC = T448.SC
NAME = {0: "p 0 (T595)", 50: "p .5", 100: "p 1"}


def value(k, v): return v[0] if k == "drift" else v


def held(x, voy, k): return SC.match(k, x["t448"][k], voy[k])


def main():
    voy = json.loads((RES / "t595/runs_B.json").read_text())["voynich"]["t448"]
    zl = json.loads((ROOT / "controls.json").read_text())["zl_b"]
    runs = {p: [json.loads((ROOT / f"runs/p{p}_seed{s}.json").read_text()) for s in SEEDS] for p in ARMS}
    n = {p: {k: sum(held(x, voy, k) for x in runs[p]) for k in T448.KEYS} for p in ARMS}
    med = {p: median(x["D"]["d"] for x in runs[p]) for p in ARMS}
    reading = {p: {k: "kept" if n[p][k] >= min(n[0][k], 4) else "lost" if n[p][k] <= n[0][k] - 2 else "neither"
                   for k in T448.KEYS} for p in ARMS[1:]}
    sound = {p: all(x["sound"] for x in runs[p]) for p in ARMS}
    lost = {p: [k for k in T448.KEYS if reading[p][k] == "lost"] for p in ARMS[1:]}
    favored = [p for p in ARMS[1:] if sound[p] and BAND[0] <= med[p] <= BAND[1] and set(reading[p].values()) == {"kept"}]
    reach = [p for p in ARMS[1:] if sound[p] and med[p] < REACH]
    verdict = "favored" if favored else "refuted" if all(lost[p] for p in reach) else "partial"
    md = ["# T699 tables", "", "## D per seed and arm", "",
          f"Band {BAND[0]:+.3f} to {BAND[1]:+.3f}. ZL B {zl['d']:+.3f} ({zl['low']:+.3f} to {zl['high']:+.3f}), IT2a B {IT2A:+.3f}.", "",
          "| Arm | " + " | ".join(map(str, SEEDS)) + " | Median | In band |", "|---|" + "---:|" * 6 + "---|"]
    for p in ARMS:
        md.append(f"| {NAME[p]} | " + " | ".join(f"{x['D']['d']:+.3f}" for x in runs[p])
                  + f" | {med[p]:+.3f} | {'yes' if BAND[0] <= med[p] <= BAND[1] else 'no'} |")
    md += ["", "## The 12 fitted traits, section B", "",
           "Median value over seeds, then the number of seeds in the Voynich band. Drift shows rho.", "",
           "| Trait | Voynich | p 0 | n0 | p .5 | n | Reading | p 1 | n | Reading |",
           "|---|---:|---:|---:|---:|---:|---|---:|---:|---|"]
    for k in T448.KEYS:
        f = lambda v: f"{v:.0f}" if k == "types" else f"{v:.3f}"
        cells = [SC.LABEL[k], f(value(k, voy[k]))]
        for p in ARMS:
            cells += [f(median(value(k, x["t448"][k]) for x in runs[p])), str(n[p][k])]
            if p: cells.append(reading[p][k])
        md.append("| " + " | ".join(cells) + " |")
    md += ["", "## Beside", "",
           "| Arm | Seed | Overruns | Looked | Fitted | Respelled, continuing finals | Respelled, all finals "
           "| Paragraph-final D | First-word D | Recovered | Words | Lines |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    share = lambda c: f"{c[0] / c[1]:.1%}"
    for p in ARMS:
        for x in runs[p]:
            log = x["log"]
            md.append(f"| {NAME[p]} | {x['seed']} | {log.get('overruns', 0)} | {log.get('looked', 0)} | {log.get('fitted', 0)} "
                      f"| {share(x['finals']['continuing'])} | {share(x['finals']['all'])} | {x['D']['final'][0]:+.3f} "
                      f"| {x['D']['first'][0]:+.3f} | {x['recovered']:.2%} | {x['words']} | {x['lines']} |")
    md += ["", "| Arm | Median respelled, continuing finals | Median paragraph-final D | Median first-word D |",
           "|---|---:|---:|---:|"]
    for p in ARMS:
        md.append(f"| {NAME[p]} | {median(x['finals']['continuing'][0] / x['finals']['continuing'][1] for x in runs[p]):.1%} "
                  f"| {median(x['D']['final'][0] for x in runs[p]):+.3f} | {median(x['D']['first'][0] for x in runs[p]):+.3f} |")
    md.append(f"| Voynich ZL B | — | {zl['final'][0]:+.3f} | {zl['first'][0]:+.3f} |")
    md += ["", "## Verdict", "", f"Every text reads back: {all(sound.values())}. Arms in band with all 12 kept: "
           f"{', '.join(NAME[p] for p in favored) or 'none'}. **{verdict.capitalize()}.**"]
    (ROOT / "tables.md").write_text("\n".join(md) + "\n")
    (ROOT / "t699.json").write_text(json.dumps(dict(median=med, held=n, reading=reading, sound=sound, verdict=verdict), indent=1) + "\n")
    graph(zl, runs, med)
    print("\n".join(md))


def graph(zl, runs, med):
    colors, shapes = [g.SERIES[0], g.SERIES[1]], ["circle", "square"]
    rows = [("Voynich ZL, B", None), *((f"B scribe, {NAME[p]}", p) for p in ARMS)]
    svg = g.Svg(900)
    svg.text(16, 26, "Fitting words to the margin shortens the last word as much as B does", 17, g.INK, weight="bold")
    svg.text(16, 47, "D: a continuing line's last word against its other words. Dots are seeds, ticks their median.")
    g.legend(svg, 868, 72, [("Voynich", colors[0]), ("Generated", colors[1])])
    x0, y0, width, step = 180, 104, 610, 40
    height = step * len(rows)
    x, y = g.axes(svg, x0, y0, width, height, (-.35, 0), (.5, len(rows) + .5),
                  "Last length minus mean of other lengths (text SDs)", "B scribe's margin habit",
                  xfmt=lambda v: f"{v:+.2f}" if abs(v) > 1e-8 else "0", yfmt=lambda v: " " * 40)
    svg.add(f'<rect x="{x(BAND[0]):.1f}" y="{y0:.1f}" width="{x(BAND[1]) - x(BAND[0]):.1f}" height="{height:.1f}" '
            f'fill="{colors[0]}" fill-opacity="0.14"/>')
    svg.text(x((BAND[0] + BAND[1]) / 2), y0 - 8, "band", 10, g.INK, "middle")
    svg.text(875, y0 - 8, "Median D", 11, g.INK, "end", "bold")
    print("| Text | Median D | Lowest | Highest |\n|---|---:|---:|---:|")
    for i, (name, p) in enumerate(rows):
        cy = y(len(rows) - i)
        svg.text(x0 - 9, cy + 4, name, 11, g.INK, "end")
        if p is None:
            center, low, high = zl["d"], zl["low"], zl["high"]
            svg.line(x(low), cy, x(high), cy, colors[0], 2)
            g.marker(svg, shapes[0], x(center), cy, colors[0], f"{name} · {center:+.3f} ({low:+.3f} to {high:+.3f})")
        else:
            values = [r["D"]["d"] for r in runs[p]]
            center, low, high = med[p], min(values), max(values)
            svg.line(x(center), cy - 11, x(center), cy + 11, g.INK, 2)
            for seed, d in zip(SEEDS, values):
                g.marker(svg, shapes[1], x(d), cy, colors[1], f"{name} · seed {seed} · {d:+.3f}")
        svg.text(875, cy + 4, f"{center:+.3f}", 11, g.INK, "end", tabular=True)
        print(f"| {name} | {center:+.3f} | {low:+.3f} | {high:+.3f} |")
    h = g.footnote(svg, ["T595 B scribe", "t699_run.py"], g.host_specs(),
                   ["The Voynich bar is a 95% page interval; generator spread is over seeds."],
                   y0 + height + 56, "https://github.com/nmoinvaz/voynich-log")
    (ROOT / "t699.svg").write_text(svg.finish(h))


if __name__ == "__main__":
    main()
