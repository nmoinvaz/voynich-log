"""T595 verdict, tables and graph. Plan: results/t595/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t595_report.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t592_split_size as S  # noqa: E402
import data_graphs as dg  # noqa: E402

H, T448 = S.H, S.H.T448
SC, med, RES = T448.SC, statistics.median, S.RES
out = Path(sys.argv[5]).resolve()
SEEDS, BAR = range(980, 985), .985
ARMS = [("A", "A", "A"), ("A_gamma2", "A", "A, r to gamma2 (beside)"), ("B", "B", "B")]
load = lambda n: json.loads((out / n).read_text())
runs = {L: load(f"runs_{L}.json") for L in "AB"}
voy = {L: runs[L].pop("voynich") for L in "AB"}
ctl = {L: load(f"control_{L}.json") for L in "AB"}
old = json.loads((RES / "t581/t581.json").read_text())["voynich"]
for L in "AB":
    assert voy[L]["split"] == old[L]["split"] and voy[L]["gates"] == old[L]["gates"] and voy[L]["t448"]["types"] == old[L]["t448"]["types"]
    voy[L]["split4000"] = json.loads((RES / "t592/t592.json").read_text())["curves"][f"Voynich {L}"]["random"]["4000"]["split"]

seeds = {arm: [runs[L].get(f"{arm}_seed{s}", {"undecodable": "missing"}) for s in SEEDS] for arm, L, _ in ARMS}
bad = [f"{arm}_seed{s}" for arm, xs in seeds.items() for s, x in zip(SEEDS, xs)
       if "undecodable" in x or x["recovered"] < BAR or x["shared"] or x["edges_changed"] or x.get("over_cap")]
assert all(c["pass"] for c in ctl.values())
if bad: sys.exit(f"control-failed: {bad}")

for arm, L, _ in ARMS:
    for s, x in zip(SEEDS, seeds[arm]):
        stem = out / f"{L}_seed{s}" if arm == L else out / "arms" / f"{arm}_seed{s}"
        c = S.curves(S.pagewords(H.rebuild(stem)))
        assert abs(c["page"]["whole"]["split"] - x["split"]) < 1e-12
        x["split4000"] = med(d["4000"]["split"] for d in c["random"])
        x["misses"] = T448.misses(x["t448"], voy[L]["t448"])

trait = lambda k: (lambda x: x["t448"][k][0] if k == "drift" else x["t448"][k])
MEASURES = {"edge_gates": ("Edge excess", lambda x: x["gates"]["edge"], "{:+.3f}"), "edge": ("Edge MI", trait("edge"), "{:+.3f}"),
            "R": ("R", trait("R"), "{:.3f}"), "types": ("Types per 10k", trait("types"), "{:,.0f}"),
            "single": ("Singletons", lambda x: x["gates"]["single"], "{:.1%}"), "CV": ("Length CV", trait("CV"), "{:.3f}"),
            "split": ("Split share, whole", lambda x: x["split"], "{:.1%}"),
            "split4000": ("Split share, 4,000", lambda x: x["split4000"], "{:.1%}"),
            "h2c": ("h2 chars", lambda x: x["gates"]["h2c"], "{:.3f}"), "h2g": ("h2 glyphs", lambda x: x["gates"]["h2g"], "{:.3f}"),
            "near": ("Near-repeat excess", trait("near"), "{:+.1%}")}
val = lambda key, x: MEASURES[key][1](x)

summary = {}
for arm, L, _ in ARMS:
    xs, v = seeds[arm], voy[L]
    summary[arm] = {"medians": {k: med(val(k, x) for x in xs) for k in MEASURES},
                    "in_band": {k: sum(k not in x["misses"] for x in xs) for k in T448.KEYS},
                    "traits": {k: med(map(trait(k), xs)) for k in T448.KEYS},
                    "misses_median": med(len(x["misses"]) for x in xs), "misses": {s: x["misses"] for s, x in zip(SEEDS, xs)},
                    "reader_lowest": min(x["recovered"] for x in xs)}
checks = {}
for L in "AB":
    s, v = summary[L], voy[L]
    off = {k: s["medians"][k] / val(k, v) - 1 for k in ("types", "single", "split")}
    checks[L] = {"off": off, "holds": {"edge": s["in_band"]["edge"] >= 4, "R": s["in_band"]["R"] >= 4,
                                       "types": abs(off["types"]) <= .10, "singletons": abs(off["single"]) <= .10,
                                       "split": abs(off["split"]) <= .25, "misses": s["misses_median"] <= {"B": 1, "A": 2}[L]}}
a_edge_missed = 5 - summary["A"]["in_band"]["edge"]
refuted = a_edge_missed >= 4 or abs(checks["A"]["off"]["types"]) > .25
favored = all(all(c["holds"].values()) for c in checks.values())
verdict = "refuted" if refuted else "favored" if favored else "undecided"

(out / "t595.json").write_text(json.dumps({"verdict": verdict, "checks": checks, "summary": summary, "voynich": voy,
                                           "controls": ctl, "runs": {k: x for arm, xs in seeds.items()
                                           for k, x in ((f"{arm}_seed{s}", y) for s, y in zip(SEEDS, xs))}}, indent=1) + "\n")

fmt = lambda k, v: MEASURES[k][2].format(v)
md = ["## T595: two scribes", "",
      "A: T535's scribe (six tables, chart r2, s 2, h .4, f .08, r .05, q .50). B: T581's scribe (four tables, x .5, p_h .025, "
      "q .70). No fitting, seeds 980-984. Plan: `plan.md`. Plaintext: Latin Bible, `vx.bible`, the first 60,000 words "
      "(Genesis on); 56,000 letters used.", "",
      f"Verdict: **{verdict}**.", "", "### Controls", "", "| Control | Lines | Layout | Reader | Pass |", "|---|---|---|---:|---|"]
for L in "AB":
    c = ctl[L]
    md.append(f"| {L} scribe against `results/{c['reference']}` | {'identical' if c['identical'][0] else 'DIFFER'} | "
              f"{'identical' if c['identical'][1] else 'DIFFERS'} | {c['recovered']:.2%} | {'yes' if c['pass'] else 'no'} |")
md.append(f"\nReader on the 15 new texts: lowest {min(s['reader_lowest'] for s in summary.values()):.2%}.")

md += ["", "### Rule checks (registered arms)", "", "| Check | Limit | A | B |", "|---|---|---:|---:|"]
cell = lambda L, k, text: f"{text}{'' if checks[L]['holds'][k] else ' (fails)'}"
md += [f"| Edge in band | 4/5 seeds | {cell('A', 'edge', f'''{summary['A']['in_band']['edge']}/5''')} | {cell('B', 'edge', f'''{summary['B']['in_band']['edge']}/5''')} |",
       f"| R in band | 4/5 seeds | {cell('A', 'R', f'''{summary['A']['in_band']['R']}/5''')} | {cell('B', 'R', f'''{summary['B']['in_band']['R']}/5''')} |"]
for name, key, k, lim in (("Types per 10k", "types", "types", "10%"), ("Singletons", "singletons", "single", "10%"),
                          ("Split share, whole", "split", "split", "25%")):
    md.append(f"| {name} | within {lim} | " + " | ".join(
        cell(L, key, f"{fmt(k, summary[L]['medians'][k])} ({checks[L]['off'][k]:+.1%})") for L in "AB") + " |")
md.append("| Median traits missed | A 2, B 1 | " + " | ".join(cell(L, "misses", f"{summary[L]['misses_median']:g}") for L in "AB") + " |")

md += ["", "### Measures, medians of five seeds", "",
       "| Text | " + " | ".join(m[0] for m in MEASURES.values()) + " | Missed | Reader, lowest |", "|---|" + "---:|" * (len(MEASURES) + 2)]
for arm, L, label in ARMS:
    if arm == L: md.append(f"| Voynich {L} | " + " | ".join(fmt(k, val(k, voy[L])) for k in MEASURES) + " | - | - |")
    s = summary[arm]
    md.append(f"| {label} | " + " | ".join(fmt(k, s["medians"][k]) for k in MEASURES)
              + f" | {s['misses_median']:g} | {s['reader_lowest']:.2%} |")

md += ["", "### The 12 T448 traits: median, and seeds in band", "",
       "| Trait | Voynich A | " + ARMS[0][2] + " | " + ARMS[1][2] + " | Voynich B | B |", "|---|" + "---:|" * 5]
tf = {k: (MEASURES[k][2] if k in MEASURES else f) for k, f in
      (("edge", ""), ("R", ""), ("reset", "{:.2f}"), ("wordmi", "{:+.3f}"), ("near", ""), ("oneedit", "{:.1%}"), ("halves", "{:+.3f}"),
       ("drift", "{:+.2f}"), ("types", ""), ("MF", "{:+.3f}"), ("CV", ""), ("Rlast", "{:+.3f}"))}
for k in T448.KEYS:
    cells = []
    for arm, L, _ in ARMS:
        if arm == L: cells.append(tf[k].format(trait(k)(voy[L])))
        cells.append(f"{tf[k].format(summary[arm]['traits'][k])} ({summary[arm]['in_band'][k]}/5)")
    md.append(f"| {SC.LABEL[k]} | " + " | ".join(cells) + " |")

md += ["", "### Per seed", "", "| Text | Seed | Reader | Edge excess | Types | Singletons | Split | Split, 4,000 | Missed |",
       "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
for arm, L, label in ARMS:
    for s, x in zip(SEEDS, seeds[arm]):
        md.append(f"| {label} | {s} | {x['recovered']:.2%} | " + " | ".join(fmt(k, val(k, x)) for k in ("edge_gates", "types", "single", "split", "split4000"))
                  + f" | {', '.join(x['misses']) or 'none'} |")
tail = out / "reading.md"
if tail.exists(): md += ["", tail.read_text().rstrip()]
md += ["", "## Files", "", "`t595.json` (all measures, checks and per-seed miss lists), registered texts `<A|B>_seed98N.lines.jsonl` "
       "with `.layout.json`, the beside arm's in `arms/`, `t595.svg`."]
(out / "t595.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

# ratio of model to Voynich, one row per measure
ROWS = ["edge", "R", "types", "single", "split", "split4000", "CV", "h2c", "near"]


def band(k, L):
    t = val(k, voy[L])
    if k in ("types", "single"): return .10
    if k == "split": return .25
    if k in ("edge", "R", "CV", "near"): return max(.25 * abs(t), SC.FLOOR[k]) / abs(t)
    return None


look = {"A": (dg.SERIES[0], "circle", -6), "A_gamma2": (dg.SERIES[3], "diamond", 8), "B": (dg.SERIES[1], "square", 0)}
ratios = [val(k, x) / val(k, voy[L]) for arm, L, _ in ARMS for x in seeds[arm] for k in ROWS]
lo, hi = min(.7, min(ratios) - .03), max(1.3, max(ratios) + .03)
RH, W = 40, 940
svg = dg.Svg(W)
dg.caption(svg, 16, 24, "Two scribes against the two sections",
           "Model / Voynich, seeds 980-984. Markers: medians; ticks: single seeds. 1.0 is the manuscript; shaded: allowed band.")
dg.legend(svg, W - 16, 62, [("A scribe (circles)", look["A"][0]), ("A, r to gamma2, beside (diamonds)", look["A_gamma2"][0]),
                            ("B scribe (squares)", look["B"][0])])
y = 84
for L in "AB":
    svg.text(16, y + 12, f"section {L}", 12, dg.INK, weight="bold")
    top = y + 20
    X = dg.Axis(lo, hi, 170, W - 24)
    bottom = top + RH * len(ROWS)
    for i, k in enumerate(ROWS):
        cy = top + RH * i + RH / 2
        w = band(k, L)
        if w is not None:
            svg.add(f'<rect x="{X(max(lo, 1 - w)):.1f}" y="{cy - 15:.1f}" width="{X(min(hi, 1 + w)) - X(max(lo, 1 - w)):.1f}" height="30" fill="{dg.GRID}"/>')
        svg.text(160, cy + 4, MEASURES[k][0], 11, dg.INK, anchor="end")
    for t in X.ticks():
        svg.line(X(t), top, X(t), bottom, dg.GRID)
        svg.text(X(t), bottom + 14, f"{t:.2f}", 10, dg.INK_SOFT, anchor="middle")
    svg.line(X(1), top, X(1), bottom, dg.INK, 1.5)
    for arm, s_, label in ARMS:
        if s_ != L: continue
        color, shape, off = look[arm]
        for i, k in enumerate(ROWS):
            cy, t = top + RH * i + RH / 2 + off, val(k, voy[L])
            for x in seeds[arm]: svg.line(X(val(k, x) / t), cy - 5, X(val(k, x) / t), cy + 5, color)
            m = summary[arm]["medians"][k]
            dg.marker(svg, shape, X(m / t), cy, color, f"{label}, {MEASURES[k][0]}: {fmt(k, m)} against {fmt(k, t)} ({m / t:.2f})")
    y = bottom + 34
height = dg.footnote(svg, ["scripts/t595_two_scribes.py and t595_report.py", "Latin Bible, first 56,000 letters; ZL3b"],
                     dg.host_specs(), ["split share at 4,000 words, h2: no band in the rule"], y + 6, "github.com/nmoinvaz/voynich-log")
(out / "t595.svg").write_text(svg.finish(height))
