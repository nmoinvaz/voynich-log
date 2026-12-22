"""T539 report and graph from t539.json. Usage: t539_report.py REPO BIBLES WORK DL OUTDIR (results/t539)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

out = Path(sys.argv[5]); R = json.load(open(out / "t539.json")); V = R["voynich"]
load = lambda n: json.load(open(out.parent / f"{n}/{n}.json"))
P33, P35 = load("t533"), load("t535")
SEEDS = range(630, 635)
new = {L: [R["runs"][f"{L}|{s}"] for s in SEEDS] for L in "BA"}
MODELS = [("T533: habit, edge-keeping revisions, fusion f .06", "circle",
           {L: [P33["verdict_runs"][f"{L}|0.4|{s}"] for s in range(600, 605)] for L in "BA"}),
          ("T535: fusion f .08", "square", {L: [P35["runs"][f"full|{L}|{s}"] for s in range(610, 615)] for L in "BA"}),
          ("T539: T535 with f 0", "triangle", new)]
med = lambda xs, f: statistics.median(f(x) for x in xs)
md = ["## T539: T535's scribe without run-together words", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. r2, m .25, s 2, "
      "edge-keeping strict r .05, h .4, f 0, q .70 (B) and .50 (A). No fitting. Plan: `plan.md`; controls: `controls.md`."]
COLS = (("Edge MI excess", lambda y: y["gates"]["edge"], "{:+.3f}"), ("Singletons", lambda y: y["gates"]["single"], "{:.1%}"),
        ("H1 chars", lambda y: y["gates"]["h1c"], "{:.3f}"), ("H1 glyphs", lambda y: y["gates"]["h1g"], "{:.3f}"),
        ("h2 chars", lambda y: y["gates"]["h2c"], "{:.3f}"), ("h2 glyphs", lambda y: y["gates"]["h2g"], "{:.3f}"),
        ("Split share", lambda y: y["split"], "{:.1%}"), ("Near-repeat", lambda y: y["near"], "{:+.1%}"),
        ("Drift rho", lambda y: y["t448"]["drift"][0], "{:+.3f}"), ("Types per 10k", lambda y: y["t448"]["types"], "{:,.0f}"),
        ("Slot regular tokens", lambda y: y["tok_R"], "{:.1f}"), ("Slot regular types", lambda y: y["typ_R"], "{:.1f}"))
for L in "BA":
    md += ["", f"### Section {L}, seeds 630-634", "", "| Text | Reader | " + " | ".join(c[0] for c in COLS) + " | T448 missed |",
           "|---|" + "---:|" * (len(COLS) + 2)]
    row = lambda n, reader, x, miss, f: f"| {n} | {reader} | " + " | ".join(fm.format(f(x, k)) for _, k, fm in COLS) + f" | {miss} |"
    one = lambda x, k: k(x)
    md.append(row(f"Voynich {L}", "-", V[L], "-", one))
    md += [row(f"Seed {s}", f"{x['recovered']:.2%}", x, len(x["misses"]), one) for s, x in zip(SEEDS, new[L])]
    md.append(row("Median", f"{med(new[L], lambda y: y['recovered']):.2%}", new[L], f"{med(new[L], lambda y: len(y['misses'])):g}", med))
md += ["", "### Medians beside T533 and T535", "", "| Measure | " + " | ".join(f"{n} {L}" for L in "BA" for n in ("Voynich", "T533", "T535", "T539")) + " |",
       "|---|" + "---:|" * 8]
for name, k, fm in COLS[:-2]:  # T533 saved its slot shares under other names
    cells = [x for L in "BA" for x in (k(V[L]), *(med(d[L], k) for *_, d in MODELS))]
    md.append(f"| {name} | " + " | ".join(map(fm.format, cells)) + " |")
for L in "BA":
    md += ["", f"### T448 traits, section {L}", "", "| Trait | Voynich | " + " | ".join(map(str, SEEDS)) + " | Seeds matching |",
           "|---|---:|" + "---:|" * 6]
    for k in T448.KEYS:
        md.append(f"| {SC.LABEL[k]} | {SC.fmt(k, V[L]['t448'][k])} | " + " | ".join(SC.fmt(k, x["t448"][k]) + ("" if k not in x["misses"] else " ✗") for x in new[L])
                  + f" | {sum(k not in x['misses'] for x in new[L])}/5 |")
md += ["", "### Seeds of 5 missing each trait", "", "| Trait | T533 B | T535 B | T539 B | T533 A | T535 A | T539 A |", "|---|" + "---:|" * 6]
md += [f"| {SC.LABEL[k]} | " + " | ".join(str(sum(k in x["misses"] for x in d[L])) for L in "BA" for *_, d in MODELS) + " |" for k in T448.KEYS]
md.append("| Median traits missed | " + " | ".join(f"{med(d[L], lambda y: len(y['misses'])):g}" for L in "BA" for *_, d in MODELS) + " |")
m = R["median_misses"]
md += ["", "## Verdict", "", f"- Median misses: B {m['B']:g} (favored needs at most 1, refuted 3 or more), A {m['A']:g} (favored needs at most 2).",
       f"- B seeds with types per 10k inside the band: {R['types_in_band_B']}/5 (favored needs at least 4).",
       f"- Lowest recovery over the ten verdict texts: {min(x['recovered'] for L in 'BA' for x in new[L]):.2%}.",
       f"- Verdict: **{R['verdict']}**"]
(out / "t539.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

ROW, TOP, W = 36, 160, 260
H = ROW * len(T448.KEYS)
svg = dg.Svg(900)
dg.caption(svg, 16, 24, "Seeds, of 5, that miss each of the 12 traits (lower is better)",
           f"Naibbe cipher of Latin in the Voynich layout. T539 median misses: B {m['B']:g}, A {m['A']:g}.")
for k, (name, shape, _) in enumerate(MODELS):
    dg.marker(svg, shape, 24, 62 + 18 * k, dg.SERIES[k], name); svg.text(36, 66 + 18 * k, name, size=11, fill=dg.INK)
for x, L in ((215, "A"), (545, "B")):
    svg.text(x, TOP - 8, f"Section {L}", size=11, fill=dg.INK)
    X, Y = dg.axes(svg, x, TOP, W, H, (-.25, 5.25), (len(T448.KEYS) - .5, -.5), f"seeds missing the trait, section {L}", "trait",
                   xfmt=lambda v: f"{v:g}", yfmt=lambda v: "")
    for n, k in enumerate(T448.KEYS):
        if n: svg.line(x, Y(n - .5), x + W, Y(n - .5), dg.GRID, 1)
        for j, (name, shape, d) in enumerate(MODELS):
            v = sum(k in s["misses"] for s in d[L])
            dg.marker(svg, shape, X(v), Y(n) + (j - 1) * 9, dg.SERIES[j], f"{name}, {L}, {SC.LABEL[k]}: missed on {v}/5 seeds")
    if L == "B":
        dg.better_hint(svg, x, TOP, W, H, "axis", reverse=True)
        v = sum("types" in s["misses"] for s in new["B"])
        dg.callout(svg, X(v), Y(T448.KEYS.index("types")) + 9, f"T539 types: {v}/5 miss", dx=45 if v < 3 else -130, dy=18)
    else:
        v = sum("near" in s["misses"] for s in new["A"])
        dg.callout(svg, X(v), Y(T448.KEYS.index("near")) + 9, f"T539 near-repeats: {v}/5 miss", dx=45 if v < 3 else -28, dy=0)
for n, k in enumerate(T448.KEYS):
    svg.text(186, TOP + (n + .5) * ROW + 4, SC.LABEL[k], size=11, fill=dg.INK, anchor="end")
height = dg.footnote(svg, ["scripts/t539_no_fusion.py, t535_combined_edge.py, t533_*", "Latin Bible, first 56,000 letters",
                           "seeds: T533 600-604, T535 610-614, T539 630-634"], dg.host_specs(),
                     ["not a blind design: every part was chosen after its own runs"], TOP + H + 70, "github.com/nmoinvaz/voynich-log")
(out / "t539.svg").write_text(svg.finish(height))

with open(out / "t539.md", "a") as fh:
    fh.write("""
## Reading (exploratory, decides nothing)

- Types per 10k fall inside the band on all five B texts (2,493 against 2,307; T535 3,038). A stays inside, now on the low side (2,582 against 2,966).
- "Loses nothing else" does not hold. Word-pair MI misses on all ten texts, too high (B +0.131 against +0.082).
- One-off words drop: singletons B 51.6% against 67.9% (T535 65.9%), A 58.4% against 68.8% (T535 68.7%). This gate is not one of the 12 traits.
- Split share falls further, as expected: B 10.3% against 41.2%, A 5.9% against 33.2%.
- h2 falls only a little: B 2.246 to 2.185 (Voynich 1.996), A 2.211 to 2.150 (Voynich 2.143), characters.
- Slot-regular types rise away from the Voynich: B 47.7% to 67.9% (Voynich 49.6%), A 55.6% to 72.8% (Voynich 50.4%), as in T526.
- A misses halves on five seeds, near-repeats on four.
- B's median of 1 miss is the same as T535's; which trait is missed changes from types to word-pair MI.

Graph: `t539.svg` (`scripts/t539_report.py`).
""")
