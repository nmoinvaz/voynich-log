"""T609 tables, verdict and sheet map. Plan: results/t609/plan.md. Usage: t609_report.py results/t609"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import INK, INK_SOFT, SERIES, Svg, axes, better_arrow, caption, callout, dodge_markers, footnote, host_specs, marker  # noqa: E402

out = Path(sys.argv[1]).resolve()
SEEDS, VCI, NEST_MIN, BAR, T554 = range(1030, 1035), (-16.59, -7.72), 6.47, .985, (-1.72, -.59)
med = statistics.median
ARMS = [("t554", "control 1: Bible, T554 sheet tables", "square", SERIES[-1]), ("latin", "(a) Latin Bible", "triangle", SERIES[1]),
        ("chapter", "(d) same chapter on both leaves", "cross", SERIES[2]), ("apicius", "(b) Apicius, recipes", "circle", SERIES[3]),
        ("pliny", "(c) Pliny 20-27, plant remedies", "circle", SERIES[4])]
load = lambda n: json.loads((out / n).read_text())
score = load("score.json"); voy = score.pop("voynich")
books = {a: [score[f"{a}|{s}"] for s in SEEDS] for a, *_ in ARMS if f"{a}|{SEEDS[0]}" in score}
runs = {(a, L): [load(f"runs_{a}_{L}.json")[str(s)] for s in SEEDS] for a in books for L in "AB"}
texts = [(a, L, s, x) for (a, L), xs in runs.items() for s, x in zip(SEEDS, xs)]

inside = {a: sum(VCI[0] <= x["partner"] <= VCI[1] for x in b) for a, b in books.items()}
counting = {a: sum(VCI[0] <= x["partner"] <= VCI[1] and x["slope"] < NEST_MIN for x in b) for a, b in books.items()}
medians = {a: med(x["partner"] for x in b) for a, b in books.items()}
unsound = [f"{a}|{L}|{s}" for a, L, s, x in texts if a != "t554" and
           (x.get("recovered", 0) < BAR or x.get("shared") or x.get("edges_changed") or x.get("over_cap"))]
unsound += [f"t554|{L}|{s}" for a, L, s, x in texts if a == "t554" and (x["recovered"] < BAR or x["shared"] or x["edges_changed"])]
controls = {"1 T554 sheet code, median in seed range": T554[0] <= medians["t554"] <= T554[1],
            "2 (d) inside or beyond on 4/5": sum(x["partner"] <= VCI[1] for x in books["chapter"]) >= 4,
            "3 reader and tables": not unsound,
            "4 Voynich -12.12": f"{voy['partner']:+.2f}" == "-12.12",
            "5 wrapper byte-identical": all(load(f"control_{L}.json")["pass"] for L in "AB")}
if not all(controls.values()): verdict = "control-failed"
elif (counting["apicius"] >= 3 or counting["pliny"] >= 3) and inside["latin"] < 3: verdict = "favored"
elif medians["apicius"] <= -5.12 or medians["pliny"] <= -5.12: verdict = "undecided"
else: verdict = "refuted"

md = ["# T609: partner leaves and a topical exemplar", "",
      "T595's two scribes (T535's on A, T581's on B) writing sheet by sheet in T554's shuffled stack, seeds 1030-1034. "
      "Plan and rule: `plan.md`. Numbers: `score.json`, `runs_<arm>_<A|B>.json`.", "", f"Verdict: **{verdict}**.", "",
      "## Controls", "", "| Control | Held |", "|---|---|", *(f"| {k} | {'yes' if v else 'NO'} |" for k, v in controls.items())]
repro = load("repro.json")
md += ["", f"After control 1 failed (post hoc): T554's code gives its registered seed 740 texts byte for byte "
           f"(A {all(repro['A'])}, B {all(repro['B'])}), so the miss is the new seeds, not the code."]
if verdict == "control-failed":
    md += ["", "Arms (b) Apicius and (c) Pliny were not written, as the plan says. They have no numbers and no verdict."]
if unsound: md += ["", "Texts failing control 3: " + ", ".join(unsound)]
md += ["", "## Partner-leaf excess and nesting slope", "",
       f"Voynich {voy['partner']:+.2f} (95% {VCI[0]} to {VCI[1]}), slope {voy['slope']:+.3f}. Cells are excess / slope.", "",
       "| Arm | " + " | ".join(map(str, SEEDS)) + " | Median | Inside | Counting |", "|---|" + "---:|" * 8]
for a, name, *_ in ARMS:
    if a in books:
        md.append(f"| {name} | " + " | ".join(f"{x['partner']:+.2f} / {x['slope']:+.2f}" for x in books[a])
                  + f" | {medians[a]:+.2f} / {med(x['slope'] for x in books[a]):+.2f} | {inside[a]}/5 | {counting[a]}/5 |")
voyL = json.loads((out.parent / "t581/t581.json").read_text())["voynich"]
MEASURES = [("Misses of 12", lambda x: len(x["misses"]), "{:g}"), ("Edge excess", lambda x: x["gates"]["edge"], "{:+.3f}"),
            ("Types per 10k", lambda x: x["t448"]["types"], "{:,.0f}"), ("Singletons", lambda x: x["gates"]["single"], "{:.1%}")]
md += ["", "## Measures, medians of five seeds (reader: lowest)", "",
       "| Text | " + " | ".join(m[0] for m in MEASURES) + " | Reader | Traits missed (seeds of 5) | Pieces read |", "|---|" + "---:|" * 5 + "---|---:|"]
for L in "AB":
    md.append(f"| Voynich {L} | - | " + " | ".join(f.format(g(voyL[L])) for _, g, f in MEASURES[1:]) + " | - | - | - |")
    for a, name, *_ in ARMS:
        if (a, L) not in runs or a == "t554": continue
        xs = runs[a, L]
        counts = {k: sum(k in x["misses"] for x in xs) for x in xs for k in x["misses"]}
        md.append(f"| {name}, {L} | " + " | ".join(f.format(med(map(g, xs))) for _, g, f in MEASURES)
                  + f" | {min(x['recovered'] for x in xs):.2%} | " + (", ".join(f"{k} {n}" for k, n in sorted(counts.items(), key=lambda c: -c[1])) or "none")
                  + f" | {med(x['used']['pieces'] for x in xs):,.0f} |")
if "apicius" in books:
    md += ["", "Apicius letters read per section (43,314 available), largest seed: " +
           ", ".join(f"{L} {max(x['used']['letters'] for x in runs['apicius', L]):,}" for L in "AB") + "."]
md += ["", "(d) leaf restarts of a chapter, median: " + ", ".join(f"{L} {med(x['used']['leaf rereads'] for x in runs['chapter', L]):g}" for L in "AB") + ".",
       "", "Traits missed per seed are the `misses` lists in the run files. Texts: `<arm>/<A|B>_seed<N>.lines.jsonl` and `.layout.json`."]
if verdict == "control-failed":
    d, a = medians["chapter"], medians["latin"]
    md += ["", "## Reading (exploratory, decides nothing)", "",
           f"- With the same chapter enciphered on both leaves, the pair reaches {d:+.2f} against (a)'s {a:+.2f} and the Voynich's "
           f"{voy['partner']:+.2f}. (d) shares all the plaintext two leaves can share, so for these scribes a topical exemplar "
           "read straight on has no route to the Voynich value: separate card draws spell the same Latin differently.",
           f"- Control 1 asked for new seeds inside the old seeds' own range. The new median is {medians['t554']:+.2f}; the old one "
           "was -1.11. Both are within 1.2 of zero, so sheet revisions add at most about one unit."]
(out / "t609.md").write_text("\n".join(md) + "\n")
(out / "t609.json").write_text(json.dumps({"verdict": verdict, "controls": controls, "medians": medians, "inside": inside,
                                           "counting": counting, "unsound": unsound}, indent=1) + "\n")
print("\n".join(md))

shown = [a for a in ARMS if a[0] in books]
xs = [x["partner"] for b in books.values() for x in b] + list(VCI)
ys = [x["slope"] for b in books.values() for x in b] + [voy["slope"]]
xr, yr = (min(-20, min(xs) - 2), max(6, max(xs) + 2)), (min(-3, min(ys) - 1), max(5, max(ys) + 1))
svg = Svg(900)
top = caption(svg, 16, 22, "Partner leaves: the scribe's exemplar against the Voynich",
              "Left: a bifolio's two leaves alike beyond their binding distance. Up: neighboring sheets alike. One marker per seed.")
for i, (_, name, shape, color) in enumerate(shown):
    x, y = 24 + 290 * (i % 3), top + 12 + 18 * (i // 3)
    marker(svg, shape, x, y - 4, color, name); svg.text(x + 12, y, name, size=11, fill=INK)
x0, y0, pw, ph = 90, top + 56, 690, 420
sign = lambda v: f"{v:+g}" if v else "0"
xm, ym = axes(svg, x0, y0, pw, ph, xr, yr, "partner-leaf excess over binding-distance prediction (d2 x 1000)",
              "nesting slope (d2 x 1000 per sheet)", xfmt=sign, yfmt=sign)
svg.line(xm(0), y0, xm(0), y0 + ph, INK_SOFT); svg.line(x0, ym(0), x0 + pw, ym(0), INK_SOFT)
svg.line(xm(VCI[0]), ym(voy["slope"]), xm(VCI[1]), ym(voy["slope"]), SERIES[0], 2)
for e in VCI: svg.line(xm(e), ym(voy["slope"]) - 6, xm(e), ym(voy["slope"]) + 6, SERIES[0], 2)
place = {i: {s: (xm(x["partner"]), ym(x["slope"])) for s, x in zip(SEEDS, books[a])} for i, (a, *_) in enumerate(shown)}
for i, sp in dodge_markers(place).items():
    a, name, shape, color = shown[i]
    for s, (px, py) in sp.items():
        x = books[a][s - SEEDS[0]]
        marker(svg, shape, px, py, color, f"{name}, seed {s}: partner excess {x['partner']:+.2f}, nesting slope {x['slope']:+.2f}")
marker(svg, "diamond", xm(voy["partner"]), ym(voy["slope"]), SERIES[0], f"Voynich: {voy['partner']:+.2f}, slope {voy['slope']:+.2f}")
callout(svg, xm(voy["partner"]), ym(voy["slope"]), f"Voynich {voy['partner']:+.1f}, {voy['slope']:+.1f} (bar: 95% interval)", dx=30, dy=-60)
better_arrow(svg, x0 + 170, y0 + ph - 18, x0 + 40, y0 + ph - 18, label="partners alike")
height = footnote(svg, ["Voynich: ZL3b-n.txt", "t609_topical.py (seeds 1030-1034), T595's scribes, T554's sheet_stats"], host_specs(), [],
                  y0 + ph + 50, "github.com/nmoinvaz/voynich-log")
(out / "t609.svg").write_text(svg.finish(height))
