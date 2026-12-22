"""T706 tables, verdict and graph from results/t706/runs. Plan: results/t706/plan.md.
Usage: t706_report.py REPO BIBLES WORK DL"""
import json, sys
from pathlib import Path
from statistics import fmean, median
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t703_report as H  # noqa: E402

T448, SC, g, table = H.T448, H.SC, H.g, H.table
RES = HERE.parent / "results"
ROOT = RES / "t706"
SEEDS = range(980, 985)
ARMS = {"q 0": "t706/runs/q0_p0", "q 1": "t706/runs/q1_p0", "q 1, p 1": "t706/runs/q1_p100"}
BESIDE = {"p 1, q 0 (T703)": "t703/runs/A_p100"}
SCORED = ("q 1", "q 1, p 1")
BAND, REFUTE = (-.089, .111), .15


def rate(x): return x["log"]["joined"] / (x["words"] + x["log"]["joined"])


def main():
    zl = json.loads((ROOT / "controls.json").read_text())["zl"]["A"]
    voy = json.loads((RES / "t595/runs_A.json").read_text())["voynich"]["t448"]
    voy_split = json.loads((RES / "t595/runs_A.json").read_text())["voynich"]["split"]
    runs = {a: [json.loads((RES / f"{path}_seed{s}.json").read_text()) for s in SEEDS]
            for a, path in {**ARMS, **BESIDE}.items()}
    n = {a: {k: sum(SC.match(k, x["t448"][k], voy[k]) for x in xs) for k in T448.KEYS} for a, xs in runs.items()}
    med = {a: median(x["D"]["d"] for x in xs) for a, xs in runs.items()}
    reading = {a: {k: "kept" if n[a][k] >= min(n["q 0"][k], 4) else "lost" if n[a][k] <= n["q 0"][k] - 2 else "neither"
                   for k in T448.KEYS} for a in runs if a != "q 0"}
    sound = {a: all(x["sound"] and not (x.get("q") and x["joined_over"]) for x in xs) for a, xs in runs.items()}
    inside = lambda a: BAND[0] <= med[a] <= BAND[1]
    kept = lambda a: set(reading[a].values()) == {"kept"}
    if any(sound[a] and inside(a) and kept(a) for a in SCORED): verdict = "fits"
    elif not all(sound[a] for a in SCORED): verdict = "control-failed"
    elif not any(med[a] < REFUTE for a in SCORED): verdict = "refuted"
    else: verdict = "partial"

    md = ["# T706 tables", "", f"Verdict: **{verdict}**.", "",
          "The last row or column is T703's margin habit without the room check, from its records. It is not an arm here.", "",
          "## D per seed and arm", "",
          f"Band {BAND[0]:+.3f} to {BAND[1]:+.3f}. ZL A {zl['d']:+.3f} ({zl['low']:+.3f} to {zl['high']:+.3f}).", "",
          *table(["Arm", *map(str, SEEDS), "Median", "In band"],
                 [[a, *(f"{x['D']['d']:+.3f}" for x in xs), f"{med[a]:+.3f}", "yes" if inside(a) else "no"]
                  for a, xs in runs.items()]), ""]
    md += ["## The 12 fitted traits", "",
           "Median value over seeds, then the number of seeds in the Voynich band. Drift shows rho.", ""]
    head = ["Trait", "Voynich", "q 0", "n0"]
    for a in (*SCORED, *BESIDE): head += [a, "n", "Reading"]
    rows = []
    for k in T448.KEYS:
        f = lambda v: f"{v:.0f}" if k == "types" else f"{v:.3f}"
        row = [SC.LABEL[k], f(H.value(k, voy[k]))]
        for a in ("q 0", *SCORED, *BESIDE):
            row += [f(median(H.value(k, x["t448"][k]) for x in runs[a])), n[a][k]]
            if a != "q 0": row.append(reading[a][k])
        rows.append(row)
    md += [*table(head, rows), ""]

    md += ["## D by what ends the line", "",
           "Means over the five seeds. Lines are those T667 keeps. Contribution is share times mean D; the overrun-break",
           "rows add up to the text's D.", ""]
    for a, xs in runs.items():
        s = H.split_table(xs)
        rows = []
        for r in (*H.ROOMS, "all"):
            for u in ("one unit", "joined", "all"):
                c = s[r, u]
                rows.append(["any" if r == "all" else r, {"joined": "run together", "all": "any"}.get(u, u),
                             f"{c['lines']:.0f}", f"{c['share']:.1%}", "—" if c["mean"] is None else f"{c['mean']:+.3f}",
                             f"{c['part']:+.3f}"])
        e = s["paragraph end", "all"]
        rows.append(["paragraph end", "any", f"{e['lines']:.0f}", "—", f"{e['mean']:+.3f}", "—"])
        md += [f"### {a}", "",
               *table(["Room left at the break", "Last word", "Lines", "Share", "Mean D", "Contribution"], rows, 2), ""]

    md += ["## Beside", "",
           "Join rate is joins made over units written. Split share is T592's, on the whole section.", ""]
    rows = []
    for a, xs in runs.items():
        for x in xs:
            log = x["log"]
            joins = [f"{log['joined']}", f"{rate(x):.2%}", log.get("refused", 0), log.get("refused, same line", 0),
                     log.get("extra words", 0)] if "joined" in log else ["—"] * 5
            rows.append([a, x["seed"], *joins, f"{x['split']:.1%}", f"{x['D']['final'][0]:+.3f}",
                         f"{x['D']['first'][0]:+.3f}", f"{x['D']['raw']:+.3f}", f"{x['recovered']:.2%}", x["words"], x["lines"]])
    md += table(["Arm", "Seed", "Joins", "Join rate", "Refused", "Refused, same line", "Extra words", "Split share",
                 "Paragraph-final D", "First-word D", "Raw D", "Recovered", "Words", "Lines"], rows, 1)
    m = lambda xs, f: median(map(f, xs))
    md += ["", *table(["Text", "Median D", "Join rate", "Split share", "Paragraph-final D", "First-word D", "Lines"],
                      [["ZL A", f"{zl['d']:+.3f}", "—", f"{voy_split:.1%}", f"{zl['final'][0]:+.3f}", f"{zl['first'][0]:+.3f}", "—"],
                       *([a, f"{med[a]:+.3f}", f"{m(xs, rate):.2%}" if "joined" in xs[0]["log"] else "—",
                          f"{m(xs, lambda x: x['split']):.1%}", f"{m(xs, lambda x: x['D']['final'][0]):+.3f}",
                          f"{m(xs, lambda x: x['D']['first'][0]):+.3f}", f"{m(xs, lambda x: x['lines']):.0f}"]
                         for a, xs in runs.items())])]
    (ROOT / "tables.md").write_text("\n".join(md) + "\n")
    (ROOT / "t706.json").write_text(json.dumps(dict(verdict=verdict, median=med, held=n, reading=reading, sound=sound),
                                              indent=1) + "\n")
    graph(zl, runs, med)
    print("\n".join(md))


def graph(zl, runs, med):
    colors = [g.SERIES[0], g.SERIES[1], g.SERIES[-1]]
    rows = [("Voynich ZL, A", None), ("No check (T595)", "q 0"), ("Room check", "q 1"),
            ("Check and respelling", "q 1, p 1"), ("Respelling only (T703)", "p 1, q 0 (T703)")]
    svg = g.Svg(900)
    svg.text(16, 26, "A room check before joining brings A's last word into the band", 17, g.INK, weight="bold")
    svg.text(16, 47, "D: a continuing line's last word against its other words. Dots are seeds, ticks their median.")
    g.legend(svg, 868, 72, [("Voynich", colors[0]), ("This task", colors[1]), ("Earlier task", colors[2])])
    x0, y0, width, step = 180, 104, 610, 36
    height = step * len(rows)
    x, y = g.axes(svg, x0, y0, width, height, (-.4, .4), (.5, len(rows) + .5),
                  "Last length minus mean of other lengths (text SDs)", "Scribe's habits",
                  xfmt=lambda v: f"{v:+.2f}" if abs(v) > 1e-8 else "0", yfmt=lambda v: " " * 40)
    svg.add(f'<rect x="{x(BAND[0]):.1f}" y="{y0:.1f}" width="{x(BAND[1]) - x(BAND[0]):.1f}" '
            f'height="{height:.1f}" fill="{colors[0]}" fill-opacity="0.14"/>')
    svg.text(875, y0 - 8, "Median D", 11, g.INK, "end", "bold")
    svg.text(x((BAND[0] + BAND[1]) / 2), y0 - 8, "A band", 10, g.INK, "middle")
    print("| Text | Median D | Lowest | Highest |\n|---|---:|---:|---:|")
    for i, (name, a) in enumerate(rows):
        cy = y(len(rows) - i)
        svg.text(x0 - 9, cy + 4, name, 11, g.INK, "end")
        if a is None:
            center, low, high = zl["d"], zl["low"], zl["high"]
            svg.line(x(low), cy, x(high), cy, colors[0], 2)
            g.marker(svg, "circle", x(center), cy, colors[0], f"{name} · {center:+.3f} ({low:+.3f} to {high:+.3f})")
        else:
            values = [r["D"]["d"] for r in runs[a]]
            center, low, high = med[a], min(values), max(values)
            svg.line(x(center), cy - 11, x(center), cy + 11, g.INK, 2)
            for r in runs[a]:
                g.marker(svg, "square", x(r["D"]["d"]), cy, colors[2 if a in BESIDE else 1],
                         f"{name} · seed {r['seed']} · {r['D']['d']:+.3f}")
        svg.text(875, cy + 4, f"{center:+.3f}", 11, g.INK, "end", tabular=True)
        print(f"| {name} | {center:+.3f} | {low:+.3f} | {high:+.3f} |")
    h = g.footnote(svg, ["T595 A scribe", "t706_run.py"], g.host_specs(),
                   ["The Voynich bar is a 95% page interval; generator spread is over seeds."],
                   y0 + height + 56, "https://github.com/nmoinvaz/voynich-log")
    (ROOT / "t706.svg").write_text(svg.finish(h))


if __name__ == "__main__":
    main()
