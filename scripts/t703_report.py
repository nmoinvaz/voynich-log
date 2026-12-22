"""T703 tables, verdicts and graph from results/t703/runs. Plan: results/t703/plan.md.
Usage: t703_report.py REPO BIBLES WORK DL"""
import json, sys
from pathlib import Path
from statistics import fmean, median
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t448_abbreviated_latin as T448  # noqa: E402
import data_graphs as g  # noqa: E402

RES = HERE.parent / "results"
ROOT = RES / "t703"
SC = T448.SC
ARMS = {"B": ((0, 100), range(985, 990)), "A": ((0, 50, 100), range(980, 985))}
BAND = {"B": (-.294, -.196), "A": (-.089, .111)}
REFUSE = .15
NAME = {0: "p 0", 50: "p .5", 100: "p 1"}
ROOMS = ("below 0", "0 to 2", "2 to 4", "4 or more")


def value(k, v): return v[0] if k == "drift" else v


def table(head, rows, left=1):
    rule = "|" + "".join("---|" if i < left else "---:|" for i in range(len(head)))
    return ["| " + " | ".join(head) + " |", rule, *("| " + " | ".join(map(str, r)) + " |" for r in rows)]


def split_table(runs):
    """Mean over seeds of each group's share and contribution; contributions add up to the mean D."""
    def cell(keys):
        n = [sum(x["split_ends"].get(k, (0, 0))[0] for k in keys) for x in runs]
        s = [sum(x["split_ends"].get(k, (0, 0))[1] for k in keys) for x in runs]
        main = [x["D"]["main"] for x in runs]
        return dict(lines=fmean(n), share=fmean(a / m for a, m in zip(n, main)),
                    mean=sum(s) / sum(n) if sum(n) else None, part=fmean(a / m for a, m in zip(s, main)))

    groups = {(r, u): cell([f"{r}|{u}"]) for r in ROOMS for u in ("one unit", "joined")}
    groups.update({(r, "all"): cell([f"{r}|one unit", f"{r}|joined"]) for r in ROOMS})
    groups.update({("all", u): cell([f"{r}|{u}" for r in ROOMS]) for u in ("one unit", "joined")})
    groups[("all", "all")] = cell([f"{r}|{u}" for r in ROOMS for u in ("one unit", "joined")])
    groups[("paragraph end", "all")] = dict(lines=fmean(x["D"]["final_lines"] for x in runs), share=None,
                                            mean=fmean(x["D"]["final"][0] for x in runs), part=None)
    return groups


def main():
    zl = json.loads((ROOT / "controls.json").read_text())["zl"]
    runs, n, med, reading, sound, voy = {}, {}, {}, {}, {}, {}
    for L, (arms, seeds) in ARMS.items():
        voy[L] = json.loads((RES / f"t595/runs_{L}.json").read_text())["voynich"]["t448"]
        for p in arms:
            runs[L, p] = [json.loads((ROOT / f"runs/{L}_p{p}_seed{s}.json").read_text()) for s in seeds]
            n[L, p] = {k: sum(SC.match(k, x["t448"][k], voy[L][k]) for x in runs[L, p]) for k in T448.KEYS}
            med[L, p] = median(x["D"]["d"] for x in runs[L, p])
            sound[L, p] = all(x["sound"] for x in runs[L, p])
        for p in arms[1:]:
            reading[L, p] = {k: "kept" if n[L, p][k] >= min(n[L, 0][k], 4) else
                             "lost" if n[L, p][k] <= n[L, 0][k] - 2 else "neither" for k in T448.KEYS}
    inside = lambda L, p: BAND[L][0] <= med[L, p] <= BAND[L][1]
    kept = lambda L, p: set(reading[L, p].values()) == {"kept"}
    replicated = "replicated" if sound["B", 100] and inside("B", 100) and kept("B", 100) else "failed"
    if not all(sound["A", p] for p in ARMS["A"][0]): a_verdict = "control-failed"
    elif any(inside("A", p) and kept("A", p) for p in (50, 100)): a_verdict = "fits"
    elif not any(med["A", p] < REFUSE for p in ARMS["A"][0]): a_verdict = "refuses"
    else: a_verdict = "undecided"

    md = ["# T703 tables", "", f"Replication: **{replicated}**. A: **{a_verdict}**.", "", "## D per seed and arm", ""]
    for L, (arms, seeds) in ARMS.items():
        z = zl[L]
        md += [f"### Section {L}", "",
               f"Band {BAND[L][0]:+.3f} to {BAND[L][1]:+.3f}. ZL {L} {z['d']:+.3f} ({z['low']:+.3f} to {z['high']:+.3f}).", "",
               *table(["Arm", *map(str, seeds), "Median", "In band"],
                      [[NAME[p], *(f"{x['D']['d']:+.3f}" for x in runs[L, p]), f"{med[L, p]:+.3f}",
                        "yes" if inside(L, p) else "no"] for p in arms]), ""]
    md += ["## The 12 fitted traits", "",
           "Median value over seeds, then the number of seeds in the Voynich band. Drift shows rho.", ""]
    for L, (arms, _) in ARMS.items():
        head = ["Trait", "Voynich", "p 0", "n0"]
        for p in arms[1:]: head += [NAME[p], "n", "Reading"]
        rows = []
        for k in T448.KEYS:
            f = lambda v: f"{v:.0f}" if k == "types" else f"{v:.3f}"
            row = [SC.LABEL[k], f(value(k, voy[L][k]))]
            for p in arms:
                row += [f(median(value(k, x["t448"][k]) for x in runs[L, p])), n[L, p][k]]
                if p: row.append(reading[L, p][k])
            rows.append(row)
        md += [f"### Section {L}", "", *table(head, rows), ""]

    md += ["## A's D by what ends the line", "",
           "Means over the five seeds. Lines are those T667 keeps. Contribution is share times mean D; the overrun-break",
           "rows add up to the text's D. The plan registers p 0; p .5 and p 1 are beside.", ""]
    for p in ARMS["A"][0]:
        s = split_table(runs["A", p])
        rows = []
        for r in (*ROOMS, "all"):
            for u in ("one unit", "joined", "all"):
                c = s[r, u]
                rows.append(["any" if r == "all" else r, {"joined": "run together", "all": "any"}.get(u, u),
                             f"{c['lines']:.0f}", f"{c['share']:.1%}", "—" if c["mean"] is None else f"{c['mean']:+.3f}",
                             f"{c['part']:+.3f}"])
        e = s["paragraph end", "all"]
        rows.append(["paragraph end", "any", f"{e['lines']:.0f}", "—", f"{e['mean']:+.3f}", "—"])
        md += [f"### {NAME[p]}", "",
               *table(["Room left at the break", "Last word", "Lines", "Share", "Mean D", "Contribution"], rows, 2), ""]

    md += ["## Beside", ""]
    rows = []
    for (L, p), xs in runs.items():
        for x in xs:
            rows.append([L, NAME[p], x["seed"], x["log"].get("overruns", 0), x["log"].get("looked", 0), x["log"].get("fitted", 0),
                         f"{x['finals']['continuing'][0] / x['finals']['continuing'][1]:.1%}",
                         f"{x['finals']['all'][0] / x['finals']['all'][1]:.1%}", f"{x['D']['final'][0]:+.3f}",
                         f"{x['D']['first'][0]:+.3f}", f"{x['D']['raw']:+.3f}", f"{x['recovered']:.2%}", x["words"], x["lines"]])
    md += table(["Section", "Arm", "Seed", "Overruns", "Looked", "Fitted", "Respelled, continuing finals",
                 "Respelled, all finals", "Paragraph-final D", "First-word D", "Raw D", "Recovered", "Words", "Lines"], rows, 2)
    m = lambda xs, f: median(map(f, xs))
    md += ["", *table(["Text", "Median paragraph-final D", "Median first-word D", "Median respelled, continuing finals"],
                      [*([f"ZL {L}", f"{zl[L]['final'][0]:+.3f}", f"{zl[L]['first'][0]:+.3f}", "—"] for L in "BA"),
                       *([f"{L}, {NAME[p]}", f"{m(xs, lambda x: x['D']['final'][0]):+.3f}",
                          f"{m(xs, lambda x: x['D']['first'][0]):+.3f}",
                          f"{m(xs, lambda x: x['finals']['continuing'][0] / x['finals']['continuing'][1]):.1%}"]
                         for (L, p), xs in runs.items())])]
    (ROOT / "tables.md").write_text("\n".join(md) + "\n")
    (ROOT / "t703.json").write_text(json.dumps(dict(
        replication=replicated, a=a_verdict, median={f"{L}{p}": v for (L, p), v in med.items()},
        held={f"{L}{p}": v for (L, p), v in n.items()}, reading={f"{L}{p}": v for (L, p), v in reading.items()},
        sound={f"{L}{p}": v for (L, p), v in sound.items()}), indent=1) + "\n")
    graph(zl, runs, med)
    print("\n".join(md))


def graph(zl, runs, med):
    colors, shapes = [g.SERIES[0], g.SERIES[1]], ["circle", "square"]
    rows = [("Voynich ZL, B", "B", None), ("B scribe, p 0", "B", 0), ("B scribe, p 1", "B", 100),
            ("Voynich ZL, A", "A", None), *((f"A scribe, {NAME[p]}", "A", p) for p in ARMS["A"][0])]
    svg = g.Svg(900)
    svg.text(16, 26, "Fitting words to the margin moves both sections' last word down", 17, g.INK, weight="bold")
    svg.text(16, 47, "D: a continuing line's last word against its other words. Dots are seeds, ticks their median.")
    g.legend(svg, 868, 72, [("Voynich", colors[0]), ("Generated", colors[1])])
    x0, y0, width, step = 180, 104, 610, 36
    height = step * len(rows)
    x, y = g.axes(svg, x0, y0, width, height, (-.4, .4), (.5, len(rows) + .5),
                  "Last length minus mean of other lengths (text SDs)", "Scribe's margin habit",
                  xfmt=lambda v: f"{v:+.2f}" if abs(v) > 1e-8 else "0", yfmt=lambda v: " " * 40)
    for L, top, count in (("B", 0, 3), ("A", 3, 4)):
        svg.add(f'<rect x="{x(BAND[L][0]):.1f}" y="{y0 + top * step:.1f}" width="{x(BAND[L][1]) - x(BAND[L][0]):.1f}" '
                f'height="{count * step:.1f}" fill="{colors[0]}" fill-opacity="0.14"/>')
    svg.line(x0, y0 + 3 * step, x0 + width, y0 + 3 * step, g.INK, 1)
    svg.text(875, y0 - 8, "Median D", 11, g.INK, "end", "bold")
    svg.text(x((BAND["B"][0] + BAND["B"][1]) / 2), y0 - 8, "B band", 10, g.INK, "middle")
    svg.text(x((BAND["A"][0] + BAND["A"][1]) / 2), y0 - 8, "A band", 10, g.INK, "middle")
    print("| Text | Median D | Lowest | Highest |\n|---|---:|---:|---:|")
    for i, (name, L, p) in enumerate(rows):
        cy = y(len(rows) - i)
        svg.text(x0 - 9, cy + 4, name, 11, g.INK, "end")
        if p is None:
            center, low, high = zl[L]["d"], zl[L]["low"], zl[L]["high"]
            svg.line(x(low), cy, x(high), cy, colors[0], 2)
            g.marker(svg, shapes[0], x(center), cy, colors[0], f"{name} · {center:+.3f} ({low:+.3f} to {high:+.3f})")
        else:
            values = [r["D"]["d"] for r in runs[L, p]]
            center, low, high = med[L, p], min(values), max(values)
            svg.line(x(center), cy - 11, x(center), cy + 11, g.INK, 2)
            for r in runs[L, p]:
                g.marker(svg, shapes[1], x(r["D"]["d"]), cy, colors[1], f"{name} · seed {r['seed']} · {r['D']['d']:+.3f}")
        svg.text(875, cy + 4, f"{center:+.3f}", 11, g.INK, "end", tabular=True)
        print(f"| {name} | {center:+.3f} | {low:+.3f} | {high:+.3f} |")
    h = g.footnote(svg, ["T595 scribes", "t703_run.py"], g.host_specs(),
                   ["Voynich bars are 95% page intervals; generator spread is over seeds."],
                   y0 + height + 56, "https://github.com/nmoinvaz/voynich-log")
    (ROOT / "t703.svg").write_text(svg.finish(h))


if __name__ == "__main__":
    main()
