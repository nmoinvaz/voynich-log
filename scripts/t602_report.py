"""T602 cell choice, verdict, tables and graphs. Plan: results/t602/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t602_report.py REPO BIBLES WORK DL OUTDIR SLOTDL fit|final"""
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
FIT, SEEDS, BAR = range(480, 483), range(1000, 1005), .985
KS, DS = {"A": (6, 5, 4), "B": (4, 3)}, (.04, .08, .16)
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
name = lambda k, d, s: f"k{k}_d{round(d * 1000):03d}_seed{s}"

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


def summarize(runs, L, k, d, seeds):
    xs = [runs[L][name(k, d, s)] for s in seeds]
    if any("undecodable" in x for x in xs):
        return {"undecodable": {s: x["undecodable"] for s, x in zip(seeds, xs) if "undecodable" in x}}
    return {"medians": {m: med(val(m, x) for x in xs) for m in MEASURES},
            "in_band": {t: sum(t not in x["misses"] for x in xs) for t in T448.KEYS},
            "traits": {t: med(map(trait(t), xs)) for t in T448.KEYS},
            "misses_median": med(len(x["misses"]) for x in xs), "misses": {s: x["misses"] for s, x in zip(seeds, xs)},
            "reader_lowest": min(x["recovered"] for x in xs), "joined": med(x["joins"] / x["boundaries"] for x in xs),
            "mean_len": med(x["mean_len"] for x in xs)}


def table(voy, sums, rows):
    """rows are (label, section, k, d)."""
    md = ["| Text | " + " | ".join(m[0] for m in MEASURES.values()) + " | Edge, R in band | Joined | Missed | Reader, lowest |",
          "|---|" + "---:|" * (len(MEASURES) + 4)]
    for L in "AB":
        md.append(f"| Voynich {L} | " + " | ".join(fmt(m, val(m, voy[L])) for m in MEASURES) + " | - | - | - | - |")
        for label, L_, k, d in rows:
            if L_ != L: continue
            s = sums[L, k, d]
            if "undecodable" in s: md.append(f"| {label} | undecodable |" + " |" * (len(MEASURES) + 3)); continue
            md.append(f"| {label} | " + " | ".join(fmt(m, s["medians"][m]) for m in MEASURES)
                      + f" | {s['in_band']['edge']}/{len(s['misses'])}, {s['in_band']['R']}/{len(s['misses'])} | {s['joined']:.1%} "
                      f"| {s['misses_median']:g} | {s['reader_lowest']:.2%} |")
    return md


voy, grid = read("grid")
gs = {(L, k, d): summarize(grid, L, k, d, FIT) for L in "AB" for k in KS[L] for d in (0, *DS)}
off = lambda L, s, m: s["medians"][m] / val(m, voy[L]) - 1
cells = {L: [(k, d) for k in KS[L] for d in DS if "medians" in gs[L, k, d]] for L in "AB"}
eligible = {L: [c for c in cells[L] if abs(off(L, gs[(L, *c)], "types")) <= .10] for L in "AB"}
chosen = {}
for L in "AB":
    err = lambda c: abs(off(L, gs[(L, *c)], "split4000"))
    if eligible[L]: chosen[L] = min(eligible[L], key=lambda c: (err(c), c[1], -c[0]))
    else: chosen[L] = min(cells[L], key=lambda c: (abs(off(L, gs[(L, *c)], "types")), err(c), c[1], -c[0]))
half = {L: [c for c in eligible[L] if off(L, gs[(L, *c)], "split4000") > -.5] for L in "AB"}
refuted = not any(half.values())
grid_rows = [(f"{L}, k {k}, d {d:g}{' (reference)' if not d else ''}", L, k, d) for L in "AB" for k in KS[L] for d in (0, *DS)]

if STAGE == "fit":
    (out / "fit.json").write_text(json.dumps({"chosen": chosen, "eligible": eligible, "types_and_half_split": half,
                                              "refuted_on_grid": refuted}, indent=1) + "\n")
    print("\n".join(table(voy, gs, grid_rows)))
    print("eligible", eligible, "\nchosen", chosen, "\ntypes and half split", half)
    sys.exit()

assert load("fit.json")["chosen"] == {L: list(c) for L, c in chosen.items()}
voy2, ver = read("verdict")
assert voy2 == voy
ctl = {L: load(f"control_{L}.json") for L in "AB"}
assert all(c["pass"] for c in ctl.values())
assert all("undecodable" not in x for L in "AB" for x in ver[L].values()), "control-failed: a verdict seed wrote no text"
vs = {(L, k, d): summarize(ver, L, k, d, SEEDS) for L in "AB" for k in (chosen[L][0],) for d in (0, chosen[L][1])}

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
label = lambda L: f"k {chosen[L][0]}, d {chosen[L][1]:g}{'' if eligible[L] else ' (fallback)'}"

(out / "t602.json").write_text(json.dumps(
    {"verdict": verdict, "chosen": chosen, "eligible": eligible, "types_and_half_split": half, "checks": checks,
     "voynich": voy, "controls": ctl,
     "grid": {f"{L}|{k}|{d}": s for (L, k, d), s in gs.items()}, "final": {f"{L}|{k}|{d}": s for (L, k, d), s in vs.items()},
     "runs": {"grid": grid, "verdict": ver}}, indent=1) + "\n")

cellname = lambda cs: ", ".join(f"k {k} d {d:g}" for k, d in cs) or "none"
md = ["## T602: fewer spellings, more joins", "",
      "T595's two scribes with T565's table count k and T598's dropped space d. A: T535's scribe; B: T581's. Fit seeds "
      "480-482, verdict seeds 1000-1004. Plan: `plan.md`. Plaintext: Latin Bible, `vx.bible`, the first 60,000 words "
      "(Genesis on); 56,000 letters used.", "", f"Verdict: **{verdict}**.", "",
      "### Controls", "", "| Control | Lines | Layout | Reader | Pass |", "|---|---|---|---:|---|"]
for L in "AB":
    c = ctl[L]
    md.append(f"| k {c['k']}, d 0 against `results/{c['reference']}` | {'identical' if c['identical'][0] else 'DIFFER'} | "
              f"{'identical' if c['identical'][1] else 'DIFFERS'} | {c['recovered']:.2%} | {'yes' if c['pass'] else 'no'} |")
md += ["", "### Cells (fit seeds)", "", "| Section | Types within 10% | Also split 4,000 above half | Chosen |", "|---|---|---|---|",
       *(f"| {L} | {cellname(eligible[L])} | {cellname(half[L])} | {label(L)} |" for L in "AB"), "",
       "| Cell | Types per 10k | Types off | Split 4,000 | Split off |", "|---|---:|---:|---:|---:|",
       *(f"| {L}, k {k}, d {d:g} | {fmt('types', gs[L, k, d]['medians']['types'])} | {off(L, gs[L, k, d], 'types'):+.1%} | "
         f"{fmt('split4000', gs[L, k, d]['medians']['split4000'])} | {off(L, gs[L, k, d], 'split4000'):+.1%} |"
         for L in "AB" for k, d in cells[L]), "",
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

md += ["", "### Verdict seeds, medians of five", "", "d 0 on the same texts is a reference and decides nothing.", "",
       *table(voy, vs, [(f"{L}, k {chosen[L][0]}, d {d:g}", L, chosen[L][0], d) for L in "AB" for d in (0, chosen[L][1])]),
       "", "### Fit seeds, medians of three", "", *table(voy, gs, grid_rows),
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
md += ["", "## Files", "", "`t602.json` (all measures, checks and per-seed miss lists), verdict texts `<A|B>_seed100N.lines.jsonl` "
       "with `.layout.json`, fit texts in `grid/`, d 0 references in `work/`, `t602_A.svg`, `t602_B.svg`."]
(out / "t602.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

for L in "AB":
    W, X0, Y0, PW, PH = 940, 70, 96, 820, 460
    svg = dg.Svg(W)
    dg.caption(svg, 16, 24, f"Section {L}: split share against word types",
               "Each point is a cell (tables k, chance d of leaving out a space), median of fit seeds 480-482. Lines join rising d.")
    look = {k: (dg.SERIES[i], dg.SHAPES[i]) for i, k in enumerate(KS[L])}
    dg.legend(svg, W - 16, 62, [(f"k {k} ({look[k][1]}s)", look[k][0]) for k in KS[L]])
    vt, vsplit = val("types", voy[L]), 100 * val("split4000", voy[L])
    pts = {(k, d): (s["medians"]["types"], 100 * s["medians"]["split4000"]) for (L_, k, d), s in gs.items() if L_ == L and "medians" in s}
    xs = [p[0] for p in pts.values()] + [.9 * vt, 1.1 * vt]
    lo, hi = 100 * (min(xs) // 100) - 100, 100 * (max(xs) // 100) + 200
    top = max([p[1] for p in pts.values()] + [1.25 * vsplit]) * 1.12
    X, Y = dg.Axis(lo, hi, X0, X0 + PW), dg.Axis(0, top, Y0 + PH, Y0)
    band = lambda x0, x1, y0, y1: svg.add(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" fill="{dg.GRID}"/>')
    band(X(.9 * vt), X(1.1 * vt), Y0, Y0 + PH)
    band(X0, X0 + PW, Y(1.25 * vsplit), Y(.75 * vsplit))
    dg.axes(svg, X0, Y0, PW, PH, (lo, hi), (0, top), "word types per 10k tokens", "split share at 4,000 words (%)",
            xfmt=lambda v: f"{v:,.0f}", yfmt=lambda v: f"{v:.0f}")
    svg.line(X0, Y(.5 * vsplit), X0 + PW, Y(.5 * vsplit), dg.INK_SOFT, 1)
    svg.text(X0 + 6, Y(.5 * vsplit) - 6, "half the Voynich's split share", 11, dg.INK_SOFT)
    svg.text(X(.9 * vt) + 4, Y0 + PH - 8, "types within 10%", 11, dg.INK_SOFT)
    svg.text(X0 + PW - 6, Y(1.25 * vsplit) + 14, "split within 25%", 11, dg.INK_SOFT, anchor="end")
    for k in KS[L]:
        color, shape = look[k]
        line = [(X(pts[k, d][0]), Y(pts[k, d][1]), d) for d in (0, *DS) if (k, d) in pts]
        for (x1, y1, _), (x2, y2, _) in zip(line, line[1:]): svg.line(x1, y1, x2, y2, color, 2)
        for x, y, d in line:
            dg.marker(svg, shape, x, y, color, f"k {k}, d {d:g}: {pts[k, d][0]:,.0f} types, split {pts[k, d][1]:.1f}%")
            svg.text(x, y + (19 if k == KS[L][0] else -10), f"d {d:g}", 10, dg.INK_SOFT, anchor="middle")
    dg.marker(svg, "cross", X(vt), Y(vsplit), dg.INK, f"Voynich {L}: {vt:,.0f} types, split {vsplit:.1f}%")
    dg.callout(svg, X(vt), Y(vsplit), f"Voynich {L}: {vt:,.0f}, {vsplit:.1f}%", dx=40, dy=-34)
    k, d = chosen[L]
    m = vs[L, k, d]["medians"]
    dg.callout(svg, X(m["types"]), Y(100 * m["split4000"]),
               f"chosen k {k}, d {d:g}, verdict seeds: {m['types']:,.0f}, {m['split4000']:.1%}", dx=30, dy=130 if L == "A" else 150)
    dg.marker(svg, look[k][1], X(m["types"]), Y(100 * m["split4000"]), dg.INK,
              f"verdict seeds, k {k}, d {d:g}: {m['types']:,.0f} types, split {m['split4000']:.1%}")
    dg.better_hint(svg, X0, Y0, PW, PH, "inside", label="more split")
    height = dg.footnote(svg, ["scripts/t602_joins.py and t602_report.py", "Latin Bible, first 56,000 letters; ZL3b"],
                         dg.host_specs(), [], Y0 + PH + 62, "github.com/nmoinvaz/voynich-log")
    (out / f"t602_{L}.svg").write_text(svg.finish(height))
