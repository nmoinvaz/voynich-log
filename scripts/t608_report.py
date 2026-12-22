"""T608 cell choice, verdict, tables and graphs. Plan: results/t608/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t608_report.py REPO BIBLES WORK DL OUTDIR SLOTDL fit|final"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t592_split_size as S  # noqa: E402
import data_graphs as dg  # noqa: E402

H, T448 = S.H, S.H.T448
SC, med, RES = T448.SC, statistics.median, S.RES
out, STAGE = Path(sys.argv[5]).resolve(), sys.argv[7]
FIT, SEEDS, BAR = range(480, 483), range(1020, 1025), .985
JS, js = (3, 6, 10), (.1, .2, .4)
CELLS = [(J, j) for J in JS for j in js]
SIZES = ("1000", "4000", "8000", "whole")
load = lambda n: json.loads((out / n).read_text())

trait = lambda k: (lambda x: x["t448"][k][0] if k == "drift" else x["t448"][k])
split = lambda n: (lambda x: x["sizes"][n])
MEASURES = {**{f"split{n}": (f"Split {n if n == 'whole' else f'{int(n):,}'}", split(n), "{:.1%}") for n in SIZES},
            "edge_gates": ("Edge excess", lambda x: x["gates"]["edge"], "{:+.3f}"),
            "edge": ("Edge MI", trait("edge"), "{:+.3f}"), "R": ("R", trait("R"), "{:.3f}"),
            "types": ("Types per 10k", trait("types"), "{:,.0f}"),
            "single": ("Singletons", lambda x: x["gates"]["single"], "{:.1%}"), "CV": ("Length CV", trait("CV"), "{:.3f}"),
            "h2c": ("h2 chars", lambda x: x["gates"]["h2c"], "{:.3f}"), "h2g": ("h2 glyphs", lambda x: x["gates"]["h2g"], "{:.3f}"),
            "near": ("Near-repeat excess", trait("near"), "{:+.1%}")}
val = lambda k, x: MEASURES[k][1](x)
fmt = lambda k, v: MEASURES[k][2].format(v)
name = lambda J, j, s: f"J{J if j else 0}_j{round(j * 100):02d}_seed{s}"

old, t592 = json.loads((RES / "t581/t581.json").read_text())["voynich"], json.loads((RES / "t592/t592.json").read_text())


def sound(x): return x["recovered"] >= BAR and not (x["shared"] or x["edges_changed"] or x.get("over_cap"))


def read(stage):
    """A stage's runs with split share at every size and the trait misses added."""
    voy, runs = {}, {}
    for L in "AB":
        r = load(f"runs_{stage}_{L}.json")
        v = voy[L] = r.pop("voynich")
        assert v["split"] == old[L]["split"] and v["gates"] == old[L]["gates"] and v["t448"]["types"] == old[L]["t448"]["types"]
        v["sizes"] = {n: t592["curves"][f"Voynich {L}"]["random"][n]["split"] for n in SIZES}
        for x in r.values():
            if "undecodable" in x: continue
            assert sound(x)
            c = S.curves(S.pagewords(H.rebuild(out / x["file"])))
            assert abs(c["page"]["whole"]["split"] - x["split"]) < 1e-12
            x["sizes"] = {n: med(d[n]["split"] for d in c["random"]) for n in SIZES}
            x["misses"] = T448.misses(x["t448"], v["t448"])
        runs[L] = r
    return voy, runs


def summarize(runs, L, J, j, seeds):
    xs = [runs[L][name(J, j, s)] for s in seeds]
    if any("undecodable" in x for x in xs):
        return {"undecodable": {s: x["undecodable"] for s, x in zip(seeds, xs) if "undecodable" in x}}
    shares = {w: med(x["after"].get(w, 0) / x["joins"] if x["joins"] else 0 for x in xs) for w in {w for x in xs for w in x["after"]}}
    return {"medians": {m: med(val(m, x) for x in xs) for m in MEASURES},
            "in_band": {t: sum(t not in x["misses"] for x in xs) for t in T448.KEYS},
            "traits": {t: med(map(trait(t), xs)) for t in T448.KEYS},
            "misses_median": med(len(x["misses"]) for x in xs), "misses": {s: x["misses"] for s, x in zip(seeds, xs)},
            "reader_lowest": min(x["recovered"] for x in xs), "joined": med(x["joins"] / x["boundaries"] for x in xs),
            "mean_len": med(x["mean_len"] for x in xs), "after": dict(sorted(shares.items(), key=lambda p: (-p[1], p[0])))}


def table(voy, sums, rows):
    """rows are (label, section, J, j)."""
    md = ["| Text | " + " | ".join(m[0] for m in MEASURES.values()) + " | Edge, R in band | Joined | Missed | Reader, lowest |",
          "|---|" + "---:|" * (len(MEASURES) + 4)]
    for L in "AB":
        md.append(f"| Voynich {L} | " + " | ".join(fmt(m, val(m, voy[L])) for m in MEASURES) + " | - | - | - | - |")
        for label, L_, J, j in rows:
            if L_ != L: continue
            s = sums[L, J, j]
            if "undecodable" in s: md.append(f"| {label} | undecodable |" + " |" * (len(MEASURES) + 3)); continue
            md.append(f"| {label} | " + " | ".join(fmt(m, s["medians"][m]) for m in MEASURES)
                      + f" | {s['in_band']['edge']}/{len(s['misses'])}, {s['in_band']['R']}/{len(s['misses'])} | {s['joined']:.1%} "
                      f"| {s['misses_median']:g} | {s['reader_lowest']:.2%} |")
    return md


def words(shares): return ", ".join(f"`{w.replace(' ', '')}` {v:.0%}" for w, v in shares.items() if v >= .005) or "-"


voy, grid = read("grid")
gs = {(L, J, j): summarize(grid, L, J, j, FIT) for L in "AB" for J, j in [(0, 0), *CELLS]}
off = lambda L, s, m: s["medians"][m] / val(m, voy[L]) - 1
cells = {L: [c for c in CELLS if "medians" in gs[(L, *c)]] for L in "AB"}
eligible = {L: [c for c in cells[L] if abs(off(L, gs[(L, *c)], "types")) <= .10] for L in "AB"}
chosen = {}
for L in "AB":
    err = lambda c: abs(off(L, gs[(L, *c)], "split4000"))
    if eligible[L]: chosen[L] = min(eligible[L], key=lambda c: (err(c), c[1], c[0]))
    else: chosen[L] = min(cells[L], key=lambda c: (abs(off(L, gs[(L, *c)], "types")), err(c), c[1], c[0]))
half = {L: [c for c in eligible[L] if off(L, gs[(L, *c)], "split4000") > -.5] for L in "AB"}
refuted = not all(half.values())
grid_rows = [(f"{L}, J {J}, j {j:g}" if j else f"{L}, j 0 (reference)", L, J, j) for L in "AB" for J, j in [(0, 0), *CELLS]]

if STAGE == "fit":
    (out / "fit.json").write_text(json.dumps({"chosen": chosen, "eligible": eligible, "types_and_half_split": half,
                                              "refuted_on_grid": refuted}, indent=1) + "\n")
    print("\n".join(table(voy, gs, grid_rows)))
    print("eligible", eligible, "\nchosen", chosen, "\ntypes and half split", half, "\nrefuted", refuted)
    sys.exit()

assert load("fit.json")["chosen"] == {L: list(c) for L, c in chosen.items()}
voy2, ver = read("verdict")
assert voy2 == voy
ctl = {L: load(f"control_{L}.json") for L in "AB"}
assert all(c["pass"] for c in ctl.values())
assert all("undecodable" not in x for L in "AB" for x in ver[L].values()), "control-failed: a verdict seed wrote no text"
vs = {(L, *c): summarize(ver, L, *c, SEEDS) for L in "AB" for c in ((0, 0), chosen[L])}

checks = {}
for L in "AB":
    s = vs[(L, *chosen[L])]
    o = {m: off(L, s, m) for m in ("split4000", "types", "single")}
    checks[L] = {"off": o, "holds": {"split4000": abs(o["split4000"]) <= .25, "edge": s["in_band"]["edge"] >= 4,
                                     "R": s["in_band"]["R"] >= 4, "types": abs(o["types"]) <= .10,
                                     "single": abs(o["single"]) <= .10,
                                     "misses": s["misses_median"] <= {"B": 1, "A": 2}[L]}}
favored = all(eligible.values()) and all(all(c["holds"].values()) for c in checks.values())
verdict = "refuted" if refuted else "favored" if favored else "undecided"
label = lambda L: f"J {chosen[L][0]}, j {chosen[L][1]:g}{'' if eligible[L] else ' (fallback)'}"

(out / "t608.json").write_text(json.dumps(
    {"verdict": verdict, "chosen": chosen, "eligible": eligible, "types_and_half_split": half, "checks": checks,
     "voynich": voy, "controls": ctl,
     "grid": {f"{L}|{J}|{j}": s for (L, J, j), s in gs.items()}, "final": {f"{L}|{J}|{j}": s for (L, J, j), s in vs.items()},
     "runs": {"grid": grid, "verdict": ver}}, indent=1) + "\n")

cellname = lambda cs: "; ".join(f"J {J} j {j:g}" for J, j in cs) or "none"
md = ["## T608: a few short words written straight onto the next", "",
      "T595's pair (A: T535's six-table scribe; B: T581's four-table scribe). After a word that is among the J commonest words of "
      "at most 2 glyphs he has written so far in the section, with chance j the next word of the line is written straight on. "
      "Fit seeds 480-482, verdict seeds 1020-1024. Plan: `plan.md`. Plaintext: Latin Bible, `vx.bible`, the first 60,000 words "
      "(Genesis on); 56,000 letters used.", "", f"Verdict: **{verdict}**.", "",
      "### Controls", "", "| Control | Lines | Layout | Reader | Pass |", "|---|---|---|---:|---|"]
for L in "AB":
    c = ctl[L]
    md.append(f"| j 0 against `results/{c['reference']}` | {'identical' if c['identical'][0] else 'DIFFER'} | "
              f"{'identical' if c['identical'][1] else 'DIFFERS'} | {c['recovered']:.2%} | {'yes' if c['pass'] else 'no'} |")
md += ["", "### Cells (fit seeds)", "", "| Section | Types within 10% | Also split 4,000 above half | Chosen |", "|---|---|---|---|",
       *(f"| {L} | {cellname(eligible[L])} | {cellname(half[L])} | {label(L)} |" for L in "AB"), "",
       f"Half the Voynich's split share at 4,000 words: A {voy['A']['sizes']['4000'] / 2:.2%}, B {voy['B']['sizes']['4000'] / 2:.2%}.", "",
       "| Cell | Joined | Types per 10k | Types off | Split 4,000 | Split off |", "|---|---:|---:|---:|---:|---:|",
       *(f"| {L}, J {J}, j {j:g} | {gs[L, J, j]['joined']:.1%} | {fmt('types', gs[L, J, j]['medians']['types'])} | "
         f"{off(L, gs[L, J, j], 'types'):+.1%} | {fmt('split4000', gs[L, J, j]['medians']['split4000'])} | "
         f"{off(L, gs[L, J, j], 'split4000'):+.1%} |" for L in "AB" for J, j in cells[L]), "",
       "### Rule checks (chosen cells, verdict seeds)", "",
       f"A: {label('A')}. B: {label('B')}.", "", "| Check | Limit | A | B |", "|---|---|---:|---:|"]
mark = lambda L, m, text: f"{text}{'' if checks[L]['holds'][m] else ' (fails)'}"
for title, m, lim in (("Split share, 4,000 words", "split4000", "within 25%"), ("Types per 10k", "types", "within 10%"),
                      ("Singletons", "single", "within 10%")):
    md.append(f"| {title} | {lim} | " + " | ".join(
        mark(L, m, f"{fmt(m, vs[(L, *chosen[L])]['medians'][m])} ({checks[L]['off'][m]:+.1%})") for L in "AB") + " |")
for t in ("edge", "R"):
    md.append(f"| {'Edge' if t == 'edge' else t} in band | 4/5 seeds | "
              + " | ".join(mark(L, t, f"{vs[(L, *chosen[L])]['in_band'][t]}/5") for L in "AB") + " |")
md.append("| Median traits missed | A 2, B 1 | "
          + " | ".join(mark(L, "misses", f"{vs[(L, *chosen[L])]['misses_median']:g}") for L in "AB") + " |")

md += ["", "### Verdict seeds, medians of five", "", "j 0 on the same texts is a reference and decides nothing.", "",
       *table(voy, vs, [(f"{L}, J {J}, j {j:g}" if j else f"{L}, j 0", L, J, j) for L in "AB" for J, j in ((0, 0), chosen[L])]),
       "", "### Fit seeds, medians of three", "", *table(voy, gs, grid_rows),
       "", "### First part of each join", "",
       "Share of a text's joins made after each word, median over seeds (shares under 0.5% left out; medians need not sum to 100%).", "",
       "| Text | Words |", "|---|---|",
       *(f"| {L}, {label(L)}, verdict seeds | {words(vs[(L, *chosen[L])]['after'])} |" for L in "AB"),
       *(f"| {L}, J {J}, j {j:g} | {words(gs[L, J, j]['after'])} |" for L in "AB" for J, j in cells[L]),
       "", "### The 12 T448 traits at the chosen cells: median, and seeds in band", "",
       "| Trait | Voynich A | A | Voynich B | B |", "|---|---:|---:|---:|---:|"]
tf = {t: (MEASURES[t][2] if t in MEASURES else f) for t, f in
      (("edge", ""), ("R", ""), ("reset", "{:.2f}"), ("wordmi", "{:+.3f}"), ("near", ""), ("oneedit", "{:.1%}"), ("halves", "{:+.3f}"),
       ("drift", "{:+.2f}"), ("types", ""), ("MF", "{:+.3f}"), ("CV", ""), ("Rlast", "{:+.3f}"))}
for t in T448.KEYS:
    md.append(f"| {SC.LABEL[t]} | " + " | ".join(
        f"{tf[t].format(trait(t)(voy[L]))} | {tf[t].format(vs[(L, *chosen[L])]['traits'][t])} ({vs[(L, *chosen[L])]['in_band'][t]}/5)"
        for L in "AB") + " |")
md += ["", "### Per verdict seed", "",
       "| Text | Seed | Reader | Edge excess | Types | Singletons | Split 4,000 | Split, whole | Joined | Missed |",
       "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
for L in "AB":
    for s in SEEDS:
        x = ver[L][name(*chosen[L], s)]
        md.append(f"| {L} | {s} | {x['recovered']:.2%} | "
                  + " | ".join(fmt(m, val(m, x)) for m in ("edge_gates", "types", "single", "split4000", "splitwhole"))
                  + f" | {x['joins'] / x['boundaries']:.1%} | {', '.join(x['misses']) or 'none'} |")
tail = out / "reading.md"
if tail.exists(): md += ["", tail.read_text().rstrip()]
md += ["", "## Files", "", "`t608.json` (all measures, checks and per-seed miss lists), verdict texts `<A|B>_seed102N.lines.jsonl` "
       "with `.layout.json`, fit texts in `grid/`, j 0 references in `work/`, `t608_A.svg`, `t608_B.svg`."]
(out / "t608.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

t598, t602 = (json.loads((RES / f"{t}/{t}.json").read_text()) for t in ("t598", "t602"))
for L in "AB":
    W, X0, Y0, PW, PH = 940, 70, 96, 820, 460
    svg = dg.Svg(W)
    dg.caption(svg, 16, 24, f"Section {L}: split share against word types",
               "Cells: J commonest short words, chance j of writing straight on; medians of fit seeds 480-482. Lines join rising j. T598, T602: their chosen cells.")
    look = {J: (dg.SERIES[i], dg.SHAPES[i]) for i, J in enumerate(JS)}
    other = {"T598": (dg.SERIES[3], dg.SHAPES[3], t598["final"][f"{L}|{t598['chosen']}"]),
             "T602": (dg.SERIES[4], dg.SHAPES[5], t602["final"]["|".join(map(str, (L, *t602['chosen'][L])))])}
    dg.legend(svg, W - 16, 62, [(f"J {J}, {look[J][1]}", look[J][0]) for J in JS]
              + [(f"{n}, {s.replace('triangle-down', 'inverted triangle')}", c) for n, (c, s, _) in other.items()])
    vt, vsplit = val("types", voy[L]), 100 * val("split4000", voy[L])
    xy = lambda s: (s["medians"]["types"], 100 * s["medians"]["split4000"])
    pts = {(J, j): xy(gs[L, J, j]) for J, j in [(0, 0), *cells[L]]}
    m = vs[(L, *chosen[L])]["medians"]
    every = [*pts.values(), xy(vs[(L, *chosen[L])]), *(xy(s) for _, _, s in other.values())]
    xs = [p[0] for p in every] + [.9 * vt, 1.1 * vt]
    lo, hi = 100 * (min(xs) // 100) - 100, 100 * (max(xs) // 100) + 200
    top = max([p[1] for p in every] + [1.25 * vsplit]) * 1.12
    X, Y = dg.Axis(lo, hi, X0, X0 + PW), dg.Axis(0, top, Y0 + PH, Y0)
    band = lambda x0, x1, y0, y1: svg.add(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" fill="{dg.GRID}"/>')
    band(X(.9 * vt), X(1.1 * vt), Y0, Y0 + PH)
    band(X0, X0 + PW, Y(1.25 * vsplit), Y(.75 * vsplit))
    dg.axes(svg, X0, Y0, PW, PH, (lo, hi), (0, top), "word types per 10k tokens", "split share at 4,000 words (%)",
            xfmt=lambda v: f"{v:,.0f}", yfmt=lambda v: f"{v:.0f}")
    svg.line(X0, Y(.5 * vsplit), X0 + PW, Y(.5 * vsplit), dg.INK_SOFT, 1)
    svg.text(X0 + 6, Y(.5 * vsplit) - 6, "half the Voynich's split share", 11, dg.INK_SOFT)
    svg.text(X(.9 * vt) + 4, Y0 + PH - 8, "types within 10%", 11, dg.INK_SOFT)
    svg.text(X(1.1 * vt) + 8, Y(1.25 * vsplit) + 14, "split within 25%", 11, dg.INK_SOFT)
    for J in JS:
        color, shape = look[J]
        line = [(X(pts[c][0]), Y(pts[c][1]), c) for c in [(0, 0), *((J, j) for j in js)] if c in pts]
        for (x1, y1, _), (x2, y2, _) in zip(line, line[1:]): svg.line(x1, y1, x2, y2, color, 2)
        for x, y, c in line[1:]:
            dg.marker(svg, shape, x, y, color, f"J {J}, j {c[1]:g}: {pts[c][0]:,.0f} types, split {pts[c][1]:.1f}%")
    dg.marker(svg, "circle", X(pts[0, 0][0]), Y(pts[0, 0][1]), dg.INK, f"j 0: {pts[0, 0][0]:,.0f} types, split {pts[0, 0][1]:.1f}%")
    svg.text(X(pts[0, 0][0]) + 4, Y(pts[0, 0][1]) + 20, "j 0", 11, dg.INK_SOFT, anchor="middle")
    for n, (color, shape, s) in other.items():
        x, y = xy(s)
        dg.marker(svg, shape, X(x), Y(y), color, f"{n} chosen cell, verdict seeds: {x:,.0f} types, split {y:.1f}%")
    dg.marker(svg, "cross", X(vt), Y(vsplit), dg.INK, f"Voynich {L}: {vt:,.0f} types, split {vsplit:.1f}%")
    dg.callout(svg, X(vt), Y(vsplit), f"Voynich {L}: {vt:,.0f}, {vsplit:.1f}%", dx=40, dy=-34)
    dg.marker(svg, look[chosen[L][0]][1], X(m["types"]), Y(100 * m["split4000"]), dg.INK,
              f"verdict seeds, {label(L)}: {m['types']:,.0f} types, split {m['split4000']:.1%}")
    dg.callout(svg, X(m["types"]), Y(100 * m["split4000"]),
               f"chosen {label(L)}, verdict seeds: {m['types']:,.0f}, {m['split4000']:.1%}",
               dx=-30 if L == "A" else 40, dy=-150 if L == "A" else 110)
    dg.better_hint(svg, X0, Y0, PW, PH, "inside", label="more split")
    height = dg.footnote(svg, ["scripts/t608_short_joins.py and t608_report.py (T598, T602: verdict-seed medians)",
                               "Latin Bible, first 56,000 letters; ZL3b"],
                         dg.host_specs(), [], Y0 + PH + 62, "github.com/nmoinvaz/voynich-log")
    (out / f"t608_{L}.svg").write_text(svg.finish(height))
