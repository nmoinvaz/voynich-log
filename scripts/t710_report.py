"""T710 tables, verdict and graph from results/t710. Plan: results/t710/plan.md.
Usage: t710_report.py REPO BIBLES WORK DL"""
import json, sys
from pathlib import Path
from statistics import fmean, median
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t703_report as H  # noqa: E402

T448, SC, g, table = H.T448, H.SC, H.g, H.table
RES = HERE.parent / "results"
ROOT = RES / "t710"
SEEDS = range(980, 985)
BAR = {"A": .23, "B": .13}
ARMS = {"a": "a, T595", "b": "b, verse ends", "r": "r, shuffled places"}
PLACES = {"b0": "T595's closes", "b": "verse ends", "r": "shuffled places"}


def load(path): return json.loads((RES / path).read_text())


def main():
    zl = load("t710/controls.json")["zl"]
    pour = load("t710/pour.json")
    runs = {(arm, L): [load(f"t710/runs/{arm}_{L}_seed{s}.json") for s in SEEDS] for arm in ("a", "b0", "b", "r") for L in "AB"}
    voy = {L: load(f"t595/runs_{L}.json")["voynich"]["t448"] for L in "AB"}
    final = {k: median(x["D"]["final"][0] for x in xs) for k, xs in runs.items()}
    held = {k: {t: sum(SC.match(t, x["t448"][t], voy[k[1]][t]) for x in xs) for t in T448.KEYS} for k, xs in runs.items()}
    reading = {(arm, L): {t: "kept" if held[arm, L][t] >= min(held["a", L][t], 4)
                          else "lost" if held[arm, L][t] <= held["a", L][t] - 2 else "neither" for t in T448.KEYS}
               for arm in ("b", "r") for L in "AB"}
    kept = all(set(reading["b", L].values()) == {"kept"} for L in "AB")
    sound = all(x["sound"] for L in "AB" for x in runs["b", L])
    if not sound: verdict = "control-failed"
    elif all(final["b", L] >= BAR[L] for L in "AB") and kept: verdict = "favored"
    elif all(final["b", L] <= 0 for L in "AB"): verdict = "refuted"
    else: verdict = "partial"

    md = ["# T710 tables", "", f"Verdict: **{verdict}**.", "",
          "Arm r was added after arm b was read and takes no part in the verdict. It closes at places drawn by putting",
          "the verses' letter counts in a random order.", "",
          "## Paragraph-final D per seed", "",
          *table(["Section", "Arm", *map(str, SEEDS), "Median", "Bar"],
                 [[L, name, *(f"{x['D']['final'][0]:+.3f}" for x in runs[arm, L]), f"{final[arm, L]:+.3f}", f"{BAR[L]:+.2f}"]
                  for L in "AB" for arm, name in ARMS.items()], 2), "",
          *table(["ZL", "Paragraph-final D", "95% interval", "Continuing D", "First-word D"],
                 [[L, f"{v['final'][0]:+.3f}", f"{v['final'][1]:+.3f} to {v['final'][2]:+.3f}", f"{v['d']:+.3f}",
                   f"{v['first'][0]:+.3f}"] for L, v in sorted(zl.items())]), ""]
    md += ["## The 12 fitted traits", "",
           "Median value over seeds, then the number of seeds in the Voynich band. Drift shows rho.", ""]
    for L in "AB":
        rows = []
        for k in T448.KEYS:
            f = lambda v: f"{v:.0f}" if k == "types" else f"{v:.3f}"
            row = [SC.LABEL[k], f(H.value(k, voy[L][k]))]
            for arm in ARMS:
                row += [f(median(H.value(k, x["t448"][k]) for x in runs[arm, L])), held[arm, L][k]]
                if arm != "a": row.append(reading[arm, L][k])
            rows.append(row)
        md += [f"### {L}", "",
               *table(["Trait", "Voynich", "a", "n0", "b", "n", "Reading", "r", "n", "Reading"], rows), ""]

    md += ["## Every text", ""]
    md += table(["Section", "Arm", "Seed", "Paragraph-final D", "95% interval", "Continuing D", "First-word D", "Recovered",
                 "Sound", "Paragraphs", "Words", "Lines"],
                [[L, name, x["seed"], f"{x['D']['final'][0]:+.3f}", f"{x['D']['final'][1]:+.3f} to {x['D']['final'][2]:+.3f}",
                  f"{x['D']['d']:+.3f}", f"{x['D']['first'][0]:+.3f}", f"{x['recovered']:.2%}",
                  "yes" if x["sound"] else "no", x["paragraphs"], x["words"], x["lines"]]
                 for L in "AB" for arm, name in ARMS.items() for x in runs[arm, L]], 2)

    md += ["", "## How the paragraphs closed", "",
           "Medians over the five seeds. Moved is the distance from T595's close, in units. Crossing is the share of closes",
           "whose unit also holds the next place's first letter.", ""]
    rows = []
    for L in "AB":
        for arm, name in PLACES.items():
            xs = runs[arm, L]
            m = lambda f: median(map(f, xs))
            rows.append([L, name, f"{m(lambda x: x['words'] / x['paragraphs']):.1f}", f"{m(lambda x: x['closing']['moved']):.1f}",
                         f"{m(lambda x: x['closing']['later'] / x['paragraphs']):.0%}",
                         f"{m(lambda x: x['closing']['earlier'] / x['paragraphs']):.0%}",
                         "—" if arm == "b0" else f"{m(lambda x: x['closing']['crossing'] / x['paragraphs']):.0%}",
                         f"{m(lambda x: x['closing']['last_letters']):.3f}", f"{m(lambda x: x['closing']['all_letters']):.3f}",
                         f"{m(lambda x: x['closing']['units']):.0f}"])
    md += table(["Section", "Closes at", "Words a paragraph", "Moved", "Later", "Earlier", "Crossing",
                 "Letters in the last unit", "Letters in any unit", "Units used"], rows, 2)

    md += ["", "## The plain Latin Bible in the Voynich's lines", "",
           "No cipher. Lengths are letters. Dropped and first word cut are T667's line rules, which were made for",
           "manuscripts. The last column is paragraph-final D with no line rule applied.", ""]
    rows = []
    for key, v in pour["pour"].items():
        L, at, amount = key.split("|")
        rows.append([L, f"{at} ends", amount, f"{v['final'][0]:+.3f}", f"{v['final'][1]:+.3f} to {v['final'][2]:+.3f}",
                     v["final_lines"], f"{v['d']:+.3f}", f"{v['first'][0]:+.3f}", v["paragraphs"], v["words"], v["dropped"], v["cut"],
                     f"{v['raw_final']:+.3f}"])
    md += table(["Section", "Paragraphs close at", "Poured", "Paragraph-final D", "95% interval", "Final lines",
                 "Continuing D", "First-word D", "Paragraphs", "Words", "Dropped", "First word cut", "No line rules"], rows, 3)

    md += ["", "## Latin length of closing words", ""]
    md += table(["Text", "End", "Mean letters, final word", "Final words", "Mean letters, other words", "Other words",
                 "Difference"],
                [[text, end, f"{v['final']:.2f}", v["final_words"], f"{v['other']:.2f}", v["other_words"],
                  f"{v['final'] - v['other']:+.2f}"] for text, ends in pour["lengths"].items() for end, v in ends.items()], 2)
    (ROOT / "tables.md").write_text("\n".join(md) + "\n")
    out = dict(verdict=verdict, final={f"{a}|{L}": v for (a, L), v in final.items()},
               held={f"{a}|{L}": v for (a, L), v in held.items()},
               reading={f"{a}|{L}": v for (a, L), v in reading.items()}, sound=sound)
    (ROOT / "t710.json").write_text(json.dumps(out, indent=1) + "\n")
    graph(zl, pour["pour"], runs, final)
    print("\n".join(md))


def graph(zl, pour, runs, final):
    colors = [g.SERIES[0], g.SERIES[1], g.SERIES[-1]]
    spec = [("Voynich ZL", "zl"), ("As T595", "a"), ("Close at verse ends", "b"), ("Shuffled places", "r"),
            ("Latin, section's amount", "section"), ("Latin, whole Bible", "whole Bible")]
    rows = [(L, name, kind) for L in "AB" for name, kind in spec]
    svg = g.Svg(900)
    svg.text(16, 26, "Verse ends lift the cipher's last word a little, as any placed close does", 17, g.INK, weight="bold")
    svg.text(16, 47, "Paragraph-final D. Squares are seeds with a tick at their median; lines are 95% page intervals.")
    g.legend(svg, 868, 72, [("Voynich", colors[0]), ("Cipher pair", colors[1]), ("Plain Latin, verse ends", colors[2])])
    x0, y0, width, step = 196, 108, 594, 28
    height = step * len(rows)
    x, y = g.axes(svg, x0, y0, width, height, (-.3, .7), (.5, len(rows) + .5),
                  "Last length minus mean of other lengths (line SDs)", "Section and text",
                  xfmt=lambda v: f"{v:+.1f}" if abs(v) > 1e-8 else "0", yfmt=lambda v: " " * 44)
    svg.text(875, y0 - 8, "D", 11, g.INK, "end", "bold")
    for n, L in enumerate("AB"):
        top, bottom = y0 + n * step * len(spec), y0 + (n + 1) * step * len(spec)
        svg.line(x(BAR[L]), top + 3, x(BAR[L]), bottom - 3, g.INK, 1)
        svg.text(x(BAR[L]) - 4, top + 12, f"{L} bar {BAR[L]:+.2f}", 10, g.INK, "end")
    print("| Section | Text | D | Lowest | Highest |\n|---|---|---:|---:|---:|")
    for i, (L, name, kind) in enumerate(rows):
        cy = y(len(rows) - i)
        label = f"{L}  {name}"
        svg.text(x0 - 9, cy + 4, label, 11, g.INK, "end")
        if kind in ("a", "b", "r"):
            values = [r["D"]["final"][0] for r in runs[kind, L]]
            center, low, high = final[kind, L], min(values), max(values)
            svg.line(x(center), cy - 9, x(center), cy + 9, g.INK, 2)
            for r in runs[kind, L]:
                v = r["D"]["final"][0]
                g.marker(svg, "square", x(v), cy, colors[1], f"{label} · seed {r['seed']} · {v:+.3f}")
        else:
            center, low, high = zl[L]["final"] if kind == "zl" else pour[f"{L}|verse|{kind}"]["final"]
            color = colors[0 if kind == "zl" else 2]
            svg.line(x(low), cy, x(high), cy, color, 2)
            g.marker(svg, "circle", x(center), cy, color, f"{label} · {center:+.3f} ({low:+.3f} to {high:+.3f})")
        svg.text(875, cy + 4, f"{center:+.3f}", 11, g.INK, "end", tabular=True)
        print(f"| {L} | {name} | {center:+.3f} | {low:+.3f} | {high:+.3f} |")
    h = g.footnote(svg, ["T595 pair", "t710_run.py", "t710_pour.py"], g.host_specs(),
                   ["Shuffled places was added after the verse-end arm was read."],
                   y0 + height + 56, "https://github.com/nmoinvaz/voynich-log")
    (ROOT / "t710.svg").write_text(svg.finish(h))


if __name__ == "__main__":
    main()
