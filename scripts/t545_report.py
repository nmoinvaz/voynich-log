"""Write t545.md from t545.json. Usage: t545_report.py REPO BIBLES WORK DL OUTDIR (results/t545)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

out = Path(sys.argv[5]); R = json.loads((out / "t545.json").read_text())
NAMES = {"bible": "Latin Bible", "italian": "Italian Bible"}
H, FIT, SEEDS, med = R["chosen"], range(480, 483), range(670, 675), statistics.median
V, runs = R["voynich"], R["runs"]
get = lambda n, h, seeds: [runs[f"{n}|{h}|{s}"] for s in seeds]


def cells(x):
    g, d = x["gates"], x["t448"]["drift"]
    return (f"{d[0]:+.3f} ({d[1]:.3f}) | {x['near']:+.1%} | {x['split']:.1%} | {g['edge']:+.3f} | {g['single']:.1%} | "
            f"{g['h1c']:.3f} / {g['h1g']:.3f} | {g['h2c']:.3f} / {g['h2g']:.3f} | {g['tokens']:,}")


HEAD = ("| Drift rho (p) | Near-repeat | Split share | Edge MI excess | Singletons | H1 chars / glyphs | h2 chars / glyphs | Tokens "
        "| Reader | T448 missed |")
RULE = "---:|" * 10
missed = lambda x: f"{len(x['misses'])}: {', '.join(x['misses']) or 'none'}"
md = ["## T545: Currier A with its own nearest-card habit", "",
      "Plan: plan.md (registered before any run). Controls: controls.md. A q .50, m .25, s 0, f .06, r .05, as T533.", "",
      "### Fit on A, Latin Bible, seeds 480-482", "",
      "| h | Near-repeat excess, median | Distance from Voynich (+24.9%) | Reader, lowest | T448 missed, median |", "|---:|---:|---:|---:|---:|"]
for h, m in R["fit_median_near"].items():
    xs = get("bible", h, FIT)
    md.append(f"| {h} | {m:+.1%} | {m - V['near']:+.1%} | {min(x['recovered'] for x in xs):.2%} | {med(len(x['misses']) for x in xs):g} |")
md += ["", f"Chosen h: **{H}**. Within 50% of the Voynich: h {', '.join(map(str, R['within_50']))}.", "",
       "### Verdict, seeds 670-674", "",
       "| Plaintext | Median A misses (favored: <= 1) | Seeds with near-repeats in band (favored: >= 4/5) | Median near-repeat excess |",
       "|---|---:|---:|---:|",
       *(f"| {NAMES[n]} | {R['median_misses'][n]:g} | {R['near_in_band'][n]}/5 | {med(x['near'] for x in get(n, H, SEEDS)):+.1%} |" for n in NAMES),
       "", f"Verdict: **{R['verdict']}**", ""]
for title, groups in (("verdict texts", [(n, H, SEEDS) for n in NAMES]), ("fit texts", [("bible", h, FIT) for h in (.1, .2, .3)])):
    md += [f"### Gates, split, reader: {title}", "", "| Plaintext | h | Seed " + HEAD, "|---|---:|---:|" + RULE[:-len("---:|")] + "---|",
           f"| Voynich A | - | - | {cells(V)} | - | - |"]
    for n, h, seeds in groups:
        md += [f"| {NAMES[n]} | {h} | {s} | {cells(x)} | {x['recovered']:.2%} | {missed(x)} |" for s, x in zip(seeds, get(n, h, seeds))]
    md.append("")
for n in NAMES:
    md += [f"### T448 traits: {NAMES[n]}, section A, h {H}", "",
           "| Trait | Voynich | " + " | ".join(map(str, SEEDS)) + " | Matched |", "|---|" + "---:|" * 7]
    for k in T448.KEYS:
        md.append(f"| {SC.LABEL[k]} | {T448.fmt(k, V['t448'][k])} | " + " | ".join(
            T448.fmt(k, x["t448"][k]) + (" *" if k in x["misses"] else "") for x in get(n, H, SEEDS))
            + f" | {sum(k not in x['misses'] for x in get(n, H, SEEDS))}/5 |")
    md += ["", "\\* = missed.", ""]
md += ["Saved texts: every scored text, `<plaintext>_A_h<100h>_seed<seed>.lines.jsonl` with its layout. Seed 670 of each plaintext is",
       "`bible_A_h30_seed670` and `italian_A_h30_seed670`. Graph: `t545.svg` (`scripts/t545_graph.py`)."]
md += ["", "## Reading", "", "Written after seeing the results. It changes nothing above.", "",
       "- A weaker habit for A brings the Latin Bible's median near-repeat excess close to the Voynich on the fit seeds (+28.5% at h .3), but on fresh seeds it is +32.0%, in the band on 2 of 5.",
       "- The h fitted on Latin does not carry to Italian: +43.7% median, in the band on no seed (T543 at h .4: +64.0%). A lower h for Italian is untested.",
       "- Lowering h does not remove other misses. Word types are missed on all ten verdict seeds. Types rise as h falls (fit medians 3,883 at h .3, 3,954 at h .1), so the plan's reason (the habit adds types) was wrong: the habit removes some.",
       "- Edge MI excess and R are missed on 7 of 10 verdict seeds. Their values sit at the edge of the band (medians +0.087 and +0.088, band from +0.089; T533 at h .4: +0.092), and the fit seeds at h .3 miss them once in three.",
       "- Median misses are 4 on both plaintexts, against 2 (T533, Latin, h .4) and 3 (T543, Italian, h .4) on other seeds. A lower A habit trades near-repeats for no gain in the trait count.",
       "- Split share stays at 9.5% and 11.5% against the Voynich's 33.2%.",
       "- One h per hand, fitted on one plaintext, does not account for A's near-repeats. This does not test whether A and B were written by different hands."]
(out / "t545.md").write_text("\n".join(md) + "\n"); print("\n".join(md[:22]))
print()
for n in NAMES:
    xs = get(n, H, SEEDS)
    print(n, "misses", [len(x["misses"]) for x in xs], {k: c for k in T448.KEYS if (c := sum(k in x["misses"] for x in xs))},
          "near", [f"{x['near']:+.1%}" for x in xs], "split", f"{med(x['split'] for x in xs):.1%}",
          "h2c", f"{med(x['gates']['h2c'] for x in xs):.3f}", "types", f"{med(x['t448']['types'] for x in xs):.0f}")
