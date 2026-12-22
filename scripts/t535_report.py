"""T535 report and graph from t535.json. Usage: t535_report.py REPO BIBLES WORK DL OUTDIR (results/t535)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

out = Path(sys.argv[5]); R = json.load(open(out / "t535.json")); V = R["voynich"]
load = lambda n: json.load(open(out.parent / f"{n}/{n}.json"))
P9, P30, P31 = load("t509"), load("t530"), load("t531")
run = lambda a, L, s: R["runs"][f"{a}|{L}|{s}"]
SEEDS = range(610, 615)
full = {L: [run("full", L, s) for s in SEEDS] for L in "BA"}
MODELS = [("T509: deck s 2, fusion .06 (B only)", "circle", {"B": [x["misses"] for x in P9["seeds"].values()]}),
          ("T530: edge-keeping revisions, no habit (f .06)", "square",
           {L: [[k for k, ok in P30["runs"][f"t530|{L}|{s}"]["match"].items() if not ok] for s in range(590, 595)] for L in "AB"}),
          ("T531: habit and fusion, revisions change edges", "diamond",
           {L: [P31["verdict_runs"][f"{L}|0.4|0.08|{s}"]["misses"] for s in range(580, 585)] for L in "AB"}),
          ("T535: T531 with edge-keeping revisions", "triangle", {L: [x["misses"] for x in full[L]] for L in "AB"})]
assert all(len(x) == 5 for *_, d in MODELS for x in d.values())
med = lambda xs, f: statistics.median(f(x) for x in xs)
pc = lambda v: f"{v:.1%}"
md = ["## T535: T531's combined scribe with edge-keeping revisions", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. r2, m .25, s 2, "
      "edge-keeping strict r .05, h .4, f .08, q .70 (B) and .50 (A). No fitting. Plan: `plan.md`; controls: `controls.md`."]
for L in "BA":
    v = V[L]
    md += ["", f"### Section {L}, seeds 610-614", "",
           "| Text | Reader | Edge MI excess | Singletons | H1 chars / glyphs | h2 chars / glyphs | Split share | Near-repeat | Drift rho | Types per 10k | Slot regular tokens | Slot regular types | T448 missed |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    def row(name, reader, x, miss, f):
        return (f"| {name} | {reader} | {f(x, lambda y: y['gates']['edge']):+.3f} | {pc(f(x, lambda y: y['gates']['single']))} | "
                f"{f(x, lambda y: y['gates']['h1c']):.3f} / {f(x, lambda y: y['gates']['h1g']):.3f} | "
                f"{f(x, lambda y: y['gates']['h2c']):.3f} / {f(x, lambda y: y['gates']['h2g']):.3f} | {pc(f(x, lambda y: y['split']))} | "
                f"{f(x, lambda y: y['near']):+.1%} | {f(x, lambda y: y['t448']['drift'][0]):+.3f} | {f(x, lambda y: y['t448']['types']):,.0f} | "
                f"{f(x, lambda y: y['tok_R']):.1f} | {f(x, lambda y: y['typ_R']):.1f} | {miss} |")
    one = lambda x, k: k(x)
    md.append(row(f"Voynich {L}", "-", v, "-", one))
    md += [row(f"Seed {s}", f"{x['recovered']:.2%}", x, len(x["misses"]), one) for s, x in zip(SEEDS, full[L])]
    md.append(row("Median", f"{med(full[L], lambda y: y['recovered']):.2%}", full[L], f"{med(full[L], lambda y: len(y['misses'])):g}", med))
for L in "BA":
    md += ["", f"### T448 traits, section {L}", "", "| Trait | Voynich | " + " | ".join(map(str, SEEDS)) + " | Seeds matching |",
           "|---|---:|" + "---:|" * 6]
    for k in T448.KEYS:
        md.append(f"| {SC.LABEL[k]} | {SC.fmt(k, V[L]['t448'][k])} | " + " | ".join(SC.fmt(k, x["t448"][k]) + ("" if k not in x["misses"] else " ✗") for x in full[L])
                  + f" | {sum(k not in x['misses'] for x in full[L])}/5 |")
md += ["", "### Misses beside the earlier runs (seeds of 5 missing each trait)", "", "| Trait | T509 B | T530 B | T531 B | T535 B | T530 A | T531 A | T535 A |",
       "|---|" + "---:|" * 7]
cols = [(0, "B"), (1, "B"), (2, "B"), (3, "B"), (1, "A"), (2, "A"), (3, "A")]
md += [f"| {SC.LABEL[k]} | " + " | ".join(str(sum(k in m for m in MODELS[i][2][L])) for i, L in cols) + " |" for k in T448.KEYS]
md.append("| Median traits missed | " + " | ".join(f"{statistics.median(map(len, MODELS[i][2][L])):g}" for i, L in cols) + " |")
md += ["", "### Ablation at the fixed cell, B seeds 610-612 (descriptive)", "",
       "| Arm | Seed | Reader | T448 missed | Traits | Types per 10k | Edge MI excess (gates) | Edge MI excess (T448) |", "|---|---:|---:|---:|---|---:|---:|---:|"]
arms = (("full", "h .4, r .05, f .08"), ("h0", "h = 0"), ("r0", "r = 0"), ("f0", "f = 0"))
line = lambda n, s, reader, miss, traits, x, f: (f"| {n} | {s} | {reader} | {miss} | {traits} | {f(x, lambda y: y['t448']['types']):,.0f} | "
                                                  f"{f(x, lambda y: y['gates']['edge']):+.3f} | {f(x, lambda y: y['t448']['edge']):+.3f} |")
for a, n in arms:
    xs = [run(a, "B", s) for s in range(610, 613)]
    md += [line(n, s, f"{x['recovered']:.2%}", len(x["misses"]), ", ".join(x["misses"]), x, lambda y, k: k(y)) for s, x in zip(range(610, 613), xs)]
    md.append(line(f"**{n}**", "median", f"{med(xs, lambda y: y['recovered']):.2%}", f"{med(xs, lambda y: len(y['misses'])):g}", "-", xs, med))
md.append(f"| Voynich B | - | - | - | - | {V['B']['t448']['types']:,.0f} | {V['B']['gates']['edge']:+.3f} | {V['B']['t448']['edge']:+.3f} |")
m = R["median_misses"]
md += ["", "## Verdict", "", f"- Median misses: B {m['B']:g} (favored needs at most 2, refuted 5 or more), A {m['A']:g} (favored needs at most 3).",
       f"- Lowest recovery over the ten verdict texts: {min(x['recovered'] for L in 'BA' for x in full[L]):.2%}.",
       f"- Verdict: **{R['verdict']}**"]
(out / "t535.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

ROW, TOP, W = 40, 170, 260
H = ROW * len(T448.KEYS)
svg = dg.Svg(900)
dg.caption(svg, 16, 24, "Seeds, of 5, that miss each of the 12 traits (lower is better)",
           f"Naibbe cipher of Latin in the Voynich layout. T535 median misses: B {m['B']:g}, A {m['A']:g}.")
for k, (name, shape, _) in enumerate(MODELS):
    dg.marker(svg, shape, 24, 62 + 18 * k, dg.SERIES[k], name); svg.text(36, 66 + 18 * k, name, size=11, fill=dg.INK)
for x, L in ((215, "A"), (545, "B")):
    svg.text(x, TOP - 8, f"Section {L}", size=11, fill=dg.INK)
    X, Y = dg.axes(svg, x, TOP, W, H, (-.25, 5.25), (len(T448.KEYS) - .5, -.5), f"seeds missing the trait, section {L}", "trait",
                   xfmt=lambda v: f"{v:g}", yfmt=lambda v: "")
    for n, k in enumerate(T448.KEYS):
        if n: svg.line(x, Y(n - .5), x + W, Y(n - .5), dg.GRID, 1)
        for j, (name, shape, d) in enumerate(MODELS):
            if L not in d: continue
            v = sum(k in s for s in d[L])
            dg.marker(svg, shape, X(v), Y(n) + (j - 1.5) * 8.5, dg.SERIES[j], f"{name}, {L}, {SC.LABEL[k]}: missed on {v}/5 seeds")
    if L == "B":
        dg.better_hint(svg, x, TOP, W, H, "axis", reverse=True)
        dg.callout(svg, X(0), Y(T448.KEYS.index("edge")) + 1.5 * 8.5, "coupling back", dx=40, dy=18)
        dg.callout(svg, X(5), Y(T448.KEYS.index("types")) + 1.5 * 8.5, "types still miss", dx=-110, dy=14)
for n, k in enumerate(T448.KEYS):
    svg.text(186, TOP + (n + .5) * ROW + 4, SC.LABEL[k], size=11, fill=dg.INK, anchor="end")
height = dg.footnote(svg, ["scripts/t535_combined_edge.py, t531_combined.py, t530_edge_revisions.py", "Latin Bible, first 56,000 letters",
                           "seeds: T509 480-484, T530 590-594, T531 580-584, T535 610-614"], dg.host_specs(),
                     ["not a blind design: every part was chosen after its own runs"], TOP + H + 70, "github.com/nmoinvaz/voynich-log")
(out / "t535.svg").write_text(svg.finish(height))

with open(out / "t535.md", "a") as fh:
    fh.write("""
## Reading (exploratory, decides nothing)

- Keeping edges restores coupling at T531's settings. Edge MI and R together miss 1 of 20 section and seed cells (R, A seed 610), against all 20 in T531.
- B median misses fall from 3 to 1, A from 4 to 2.
- Types per 10k still miss on all five B texts (3,038 against 2,307). At the fixed cell, f = 0 gives 2,344 and h = 0 gives 2,607, both inside the band.
- r = 0 loses drift on 3 of 3 seeds and h = 0 loses near-repeats on 3 of 3. f = 0 misses word-pair MI on 3 of 3, but the full cell already misses it on 2 of those 3 seeds.
- f = 0 has the full cell's median misses (2) with types in the band. It was not run on A or on seeds 613-614, and choosing it now would be fitting.
- A now misses near-repeats on all five seeds (+37.3% against +24.9%, too many) and halves on four.
- Split share stays low: B 26.3% against 41.2%, A 16.2% against 33.2%.
- h2 stays high: B 2.246 against 1.996 (characters).
- Seed 610 is the weak B seed: 4 misses, drift rho +0.06.
- The traits are matched within the T448 bands, not reproduced. The plaintext, target and quire boundaries are the same as in every earlier run, and every part of the model was chosen on them.

Graph: `t535.svg` (`scripts/t535_report.py`).
""")
