"""T598 fit, verdict, tables and graph. Plan: results/t598/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t598_report.py REPO BIBLES WORK DL OUTDIR SLOTDL fit|final"""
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
FIT, SEEDS, GRID, BAR = range(480, 483), range(990, 995), (.01, .02, .04, .08), .985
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

old, t592 = json.loads((RES / "t581/t581.json").read_text())["voynich"], json.loads((RES / "t592/t592.json").read_text())


def read(stage):
    """A stage's runs with split share at every size and the trait misses added."""
    voy, runs = {}, {}
    for L in "AB":
        r = load(f"runs_{stage}_{L}.json")
        v = voy[L] = r.pop("voynich")
        assert v["split"] == old[L]["split"] and v["gates"] == old[L]["gates"] and v["t448"]["types"] == old[L]["t448"]["types"]
        v["sizes"] = {n: t592["curves"][f"Voynich {L}"]["random"][n]["split"] for n in SIZES}
        for x in r.values():
            c = S.curves(S.pagewords(H.rebuild(out / x["file"])))
            assert abs(c["page"]["whole"]["split"] - x["split"]) < 1e-12
            x["sizes"] = {n: med(d[n]["split"] for d in c["random"]) for n in SIZES}
            x["misses"] = T448.misses(x["t448"], v["t448"])
        runs[L] = r
    return voy, runs


def summarize(voy, runs, L, d, seeds):
    xs = [runs[L][f"d{round(d * 1000):03d}_seed{s}"] for s in seeds]
    return {"medians": {k: med(val(k, x) for x in xs) for k in MEASURES},
            "in_band": {k: sum(k not in x["misses"] for x in xs) for k in T448.KEYS},
            "traits": {k: med(map(trait(k), xs)) for k in T448.KEYS},
            "misses_median": med(len(x["misses"]) for x in xs), "misses": {s: x["misses"] for s, x in zip(seeds, xs)},
            "reader_lowest": min(x["recovered"] for x in xs), "joined": med(x["joins"] / x["boundaries"] for x in xs),
            "mean_len": med(x["mean_len"] for x in xs)}


def sound(x): return x["recovered"] >= BAR and not (x["shared"] or x["edges_changed"] or x.get("over_cap"))


def table(voy, sums, rows):
    """rows are (label, section, d)."""
    md = ["| Text | " + " | ".join(m[0] for m in MEASURES.values()) + " | Edge, R in band | Joined | Missed | Reader, lowest |",
          "|---|" + "---:|" * (len(MEASURES) + 4)]
    for L in "AB":
        md.append(f"| Voynich {L} | " + " | ".join(fmt(k, val(k, voy[L])) for k in MEASURES) + " | - | - | - | - |")
        for label, L_, d in rows:
            if L_ != L: continue
            s = sums[L, d]
            md.append(f"| {label} | " + " | ".join(fmt(k, s["medians"][k]) for k in MEASURES)
                      + f" | {s['in_band']['edge']}/{len(s['misses'])}, {s['in_band']['R']}/{len(s['misses'])} | {s['joined']:.1%} "
                      f"| {s['misses_median']:g} | {s['reader_lowest']:.2%} |")
    return md


voy, grid = read("grid")
assert all(sound(x) for L in "AB" for x in grid[L].values())
gs = {(L, d): summarize(voy, grid, L, d, FIT) for L in "AB" for d in (0, *GRID)}
errors = {d: sum(abs(gs[L, d]["medians"]["split4000"] / voy[L]["sizes"]["4000"] - 1) for L in "AB") for d in GRID}
chosen = min(GRID, key=lambda d: (errors[d], d))
below = all(gs[L, d]["medians"]["split4000"] < .5 * voy[L]["sizes"]["4000"] for L in "AB" for d in GRID)
grid_rows = [(f"{L}, d {d:g}{' (reference)' if not d else ''}", L, d) for L in "AB" for d in (0, *GRID)]

if STAGE == "fit":
    (out / "fit.json").write_text(json.dumps({"chosen": chosen, "errors": errors, "below_half_at_every_d": below,
                                              "summary": {f"{L}|{d}": s for (L, d), s in gs.items()}}, indent=1) + "\n")
    print("\n".join(table(voy, gs, grid_rows)))
    print("errors", errors, "chosen", chosen, "below half at every d", below)
    sys.exit()

assert load("fit.json")["chosen"] == chosen
voy2, ver = read("verdict")
assert voy2 == voy
ctl = {L: load(f"control_{L}.json") for L in "AB"}
assert all(c["pass"] for c in ctl.values())
bad = [f"{L} {k}" for L in "AB" for k, x in ver[L].items() if not sound(x)]
if bad: sys.exit(f"control-failed: {bad}")
vs = {(L, d): summarize(voy, ver, L, d, SEEDS) for L in "AB" for d in (0, chosen)}

checks = {}
for L in "AB":
    s, v = vs[L, chosen], voy[L]
    off = {k: s["medians"][k] / val(k, v) - 1 for k in ("split4000", "types", "single")}
    checks[L] = {"off": off, "holds": {"split4000": abs(off["split4000"]) <= .25, "edge": s["in_band"]["edge"] >= 4,
                                       "R": s["in_band"]["R"] >= 4, "types": abs(off["types"]) <= .10,
                                       "singletons": abs(off["single"]) <= .10,
                                       "misses": s["misses_median"] <= {"B": 1, "A": 2}[L]}}
edge_out = any(5 - vs[L, chosen]["in_band"]["edge"] >= 4 for L in "AB")
refuted = below or edge_out
favored = all(all(c["holds"].values()) for c in checks.values())
verdict = "refuted" if refuted else "favored" if favored else "undecided"

(out / "t598.json").write_text(json.dumps(
    {"verdict": verdict, "chosen": chosen, "fit_errors": errors, "below_half_at_every_d": below, "edge_out": edge_out,
     "checks": checks, "voynich": voy, "controls": ctl,
     "grid": {f"{L}|{d}": s for (L, d), s in gs.items()}, "final": {f"{L}|{d}": s for (L, d), s in vs.items()},
     "runs": {stage: runs for stage, runs in (("grid", grid), ("verdict", ver))}}, indent=1) + "\n")

md = ["## T598: both scribes now and then leave out a space", "",
      "T595's pair (A: T535's six-table scribe, f .08 as before; B: T581's four-table scribe) plus a dropped space: after each "
      "written word, with chance d, the next word of the line follows with no space. Same d for both sections. Fit seeds "
      "480-482, verdict seeds 990-994. Plan: `plan.md`. Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis "
      "on); 56,000 letters used.", "", f"Verdict: **{verdict}**.", "",
      "### Controls", "", "| Control | Lines | Layout | Reader | Pass |", "|---|---|---|---:|---|"]
for L in "AB":
    c = ctl[L]
    md.append(f"| d 0 against `results/{c['reference']}` | {'identical' if c['identical'][0] else 'DIFFER'} | "
              f"{'identical' if c['identical'][1] else 'DIFFERS'} | {c['recovered']:.2%} | {'yes' if c['pass'] else 'no'} |")
md += ["", "The reader splits at the true boundaries, so its accuracy does not depend on d. Existing fusion code (T489, run by "
       "hand 1 at f .08) is not this habit: it takes an extra plaintext unit beyond the line's word count and leaves the "
       "reader to find the boundary. Hands 2 and 3 have no fusion.", "",
       "### Fit", "", "| d | Split 4,000, A | Split 4,000, B | Sum of relative errors |", "|---:|---:|---:|---:|",
       *(f"| {d:g}{' (chosen)' if d == chosen else ''} | {gs['A', d]['medians']['split4000']:.1%} | "
         f"{gs['B', d]['medians']['split4000']:.1%} | {errors[d]:.3f} |" for d in GRID),
       f"| Voynich | {voy['A']['sizes']['4000']:.1%} | {voy['B']['sizes']['4000']:.1%} | - |", "",
       f"Split share at 4,000 words below half the Voynich's in both sections at every d: {'yes' if below else 'no'}.", "",
       f"### Rule checks (d {chosen:g}, verdict seeds)", "", "| Check | Limit | A | B |", "|---|---|---:|---:|"]
mark = lambda L, k, text: f"{text}{'' if checks[L]['holds'][k] else ' (fails)'}"
for name, key, k, lim in (("Split share, 4,000 words", "split4000", "split4000", "within 25%"),
                          ("Types per 10k", "types", "types", "within 10%"), ("Singletons", "singletons", "single", "within 10%")):
    md.append(f"| {name} | {lim} | " + " | ".join(
        mark(L, key, f"{fmt(k, vs[L, chosen]['medians'][k])} ({checks[L]['off'][key if key != 'singletons' else 'single']:+.1%})")
        for L in "AB") + " |")
for k in ("edge", "R"):
    md.append(f"| {'Edge' if k == 'edge' else k} in band | 4/5 seeds | " + " | ".join(mark(L, k, f"{vs[L, chosen]['in_band'][k]}/5") for L in "AB") + " |")
md.append("| Median traits missed | A 2, B 1 | " + " | ".join(mark(L, "misses", f"{vs[L, chosen]['misses_median']:g}") for L in "AB") + " |")

md += ["", "### Verdict seeds, medians of five", "", "d 0 on the same texts is a reference and decides nothing.", "",
       *table(voy, vs, [(f"{L}, d {d:g}", L, d) for L in "AB" for d in (0, chosen)]),
       "", "### Fit seeds, medians of three", "", *table(voy, gs, grid_rows),
       "", "### The 12 T448 traits at the chosen d: median, and seeds in band", "",
       "| Trait | Voynich A | A | Voynich B | B |", "|---|---:|---:|---:|---:|"]
tf = {k: (MEASURES[k][2] if k in MEASURES else f) for k, f in
      (("edge", ""), ("R", ""), ("reset", "{:.2f}"), ("wordmi", "{:+.3f}"), ("near", ""), ("oneedit", "{:.1%}"), ("halves", "{:+.3f}"),
       ("drift", "{:+.2f}"), ("types", ""), ("MF", "{:+.3f}"), ("CV", ""), ("Rlast", "{:+.3f}"))}
for k in T448.KEYS:
    md.append(f"| {SC.LABEL[k]} | " + " | ".join(
        f"{tf[k].format(trait(k)(voy[L]))} | {tf[k].format(vs[L, chosen]['traits'][k])} ({vs[L, chosen]['in_band'][k]}/5)"
        for L in "AB") + " |")
md += ["", "### Per verdict seed", "",
       "| Text | Seed | Reader | Edge excess | Types | Singletons | Split 4,000 | Split, whole | Joined | Missed |",
       "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
for L in "AB":
    for s in SEEDS:
        x = ver[L][f"d{round(chosen * 1000):03d}_seed{s}"]
        md.append(f"| {L} | {s} | {x['recovered']:.2%} | "
                  + " | ".join(fmt(k, val(k, x)) for k in ("edge_gates", "types", "single", "split4000", "splitwhole"))
                  + f" | {x['joins'] / x['boundaries']:.1%} | {', '.join(x['misses']) or 'none'} |")
tail = out / "reading.md"
if tail.exists(): md += ["", tail.read_text().rstrip()]
md += ["", "## Files", "", "`t598.json` (all measures, checks and per-seed miss lists), verdict texts `<A|B>_seed99N.lines.jsonl` "
       "with `.layout.json`, fit texts in `grid/`, d 0 references for seeds 990-994 in `work/`, `t598.svg`."]
(out / "t598.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

# two panels against d
W, PH = 940, 300
svg = dg.Svg(W)
dg.caption(svg, 16, 24, "Dropped spaces in the two-scribe pair",
           "Lines and filled markers: fit seeds 480-482, medians, bars from lowest to highest seed. Diamonds: verdict seeds "
           f"990-994 at d {chosen:g}. Flat thin lines: the Voynich.")
LOOK = {"A": (dg.SERIES[0], "circle"), "B": (dg.SERIES[1], "square")}
dg.legend(svg, W - 16, 62, [("section A (circles)", LOOK["A"][0]), ("section B (squares)", LOOK["B"][0])])
for i, (k, title, ylabel, yf, scale) in enumerate((
        ("split4000", "Split share at 4,000 words", "split share (%)", lambda v: f"{v:.0f}", 100),
        ("edge_gates", "Edge excess (coupling across spaces)", "edge MI excess (bits)", lambda v: f"{v:.2f}", 1))):
    y0 = 96 + i * (PH + 78)
    svg.text(70, y0 - 10, title, 12, dg.INK, weight="bold")
    every = [val(k, x) for L in "AB" for x in grid[L].values()] + [val(k, voy[L]) for L in "AB"]
    X, Y = dg.axes(svg, 70, y0, 820, PH, (0, 9), (0, max(every) * scale * 1.12), "chance d of leaving out a space (%)", ylabel,
                   xfmt=lambda v: f"{v:g}", yfmt=yf)
    for L, (color, shape) in LOOK.items():
        v = val(k, voy[L]) * scale
        svg.line(X(0), Y(v), X(9), Y(v), color, 1)
        svg.text(X(6.6), Y(v) - 9, f"Voynich {L} {fmt(k, val(k, voy[L]))}", 11, dg.INK, anchor="end")
        off = -3 if L == "A" else 3
        pts = [(X(100 * d) + off, d, gs[L, d]["medians"][k]) for d in (0, *GRID)]
        for (x1, _, a), (x2, _, b) in zip(pts, pts[1:]): svg.line(x1, Y(a * scale), x2, Y(b * scale), color, 2)
        for x, d, m in pts:
            xs = [val(k, grid[L][f"d{round(d * 1000):03d}_seed{s}"]) * scale for s in FIT]
            svg.line(x, Y(min(xs)), x, Y(max(xs)), color)
            for e in (min(xs), max(xs)): svg.line(x - 3, Y(e), x + 3, Y(e), color)
            dg.marker(svg, shape, x, Y(m * scale), color, f"{L}, d {d:g}: {fmt(k, m)}")
        m = vs[L, chosen]["medians"][k]
        dg.marker(svg, "diamond", X(100 * chosen) + off + 9, Y(m * scale), color, f"{L}, verdict seeds, d {chosen:g}: {fmt(k, m)}")
    if not i:
        L = "A"
        dg.callout(svg, X(100 * chosen) - 3, Y(gs[L, chosen]["medians"][k] * scale), f"chosen d {chosen:g}", dx=-120, dy=-30)
height = dg.footnote(svg, ["scripts/t598_dropped_space.py and t598_report.py", "Latin Bible, first 56,000 letters; ZL3b"],
                     dg.host_specs(), [], 96 + 2 * PH + 78 + 46, "github.com/nmoinvaz/voynich-log")
(out / "t598.svg").write_text(svg.finish(height))
