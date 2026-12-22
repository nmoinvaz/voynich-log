"""Write t522.md from t522.json. Usage: PYTHONHASHSEED=0 t522_report.py REPO BIBLES WORK DL OUTDIR (OUTDIR = results/t522)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

out = Path(sys.argv[5]); res = json.load(open(out / "t522.json"))
med, SEEDS = statistics.median, range(540, 545)
R, V = res["runs"], res["voynich"]


def runs(L, r): return [R[f"{L}|{r}|{s}"] for s in SEEDS]


def trait(xs, k): return tuple(med(x["t448"][k][n] for x in xs) for n in (0, 1)) if k == "drift" else med(x["t448"][k] for x in xs)


md = ["## T522: strict revised cipher tables on new seeds", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.",
      "Strict: no two letters share a spelling in a column on any quire's tables. Plan: plan.md. Controls: controls.md.",
      "", "### Drift and reader", "", "| Section | Seed | Drift rho | p | Matched | Recovered | r = 0 drift rho | r = 0 recovered |",
      "|---|---:|---:|---:|---|---:|---:|---:|"]
for L in "AB":
    md.append(f"| Voynich {L} | - | {V[L]['t448']['drift'][0]:+.3f} | {V[L]['t448']['drift'][1]:.3f} | - | - | - | - |")
    for s, x, z in zip(SEEDS, runs(L, .05), runs(L, 0)):
        md.append(f"| {L} | {s} | {x['t448']['drift'][0]:+.3f} | {x['t448']['drift'][1]:.3f} | {'yes' if x['match']['drift'] else 'no'} | "
                  f"{x['recovered']:.2%} | {z['t448']['drift'][0]:+.3f} | {z['recovered']:.2%} |")

md += ["", "### Cost: medians of five seeds", "",
       "| Section | Text | Edge MI excess | Split share | Singletons | h2 chars / glyphs | Near-repeat | T448 missed |",
       "|---|---|---:|---:|---:|---:|---:|---:|"]


def cost(L, name, g, split, near, miss):
    return (f"| {L} | {name} | {g['edge']:+.3f} | {split:.1%} | {g['single']:.1%} | {g['h2c']:.3f} / {g['h2g']:.3f} | "
            f"{near:+.1%} | {miss} |")


for L in "AB":
    v = V[L]
    md.append(cost(L, "Voynich", v["gates"], v["split"], v["t448"]["near"], "-"))
    for r, name in ((0, "unrevised, r = 0"), (.05, "strict, r = .05")):
        xs = runs(L, r)
        md.append(cost(L, name, {k: med(x["gates"][k] for x in xs) for k in ("edge", "single", "h2c", "h2g")}, med(x["split"] for x in xs),
                       med(x["t448"]["near"] for x in xs), f"{med(sum(not m for m in x['match'].values()) for x in xs):g}"))
md += ["", "Edge MI excess here is `gates.py`'s; the T448 edge trait below is measured differently."]

for L in "AB":
    md += ["", f"### T448 traits, section {L}: median, and seeds matching", "",
           "| Trait | Voynich | r = 0 | strict, r = .05 |", "|---|---:|---:|---:|"]
    for k in T448.KEYS:
        cells = [f"{T448.fmt(k, trait(runs(L, r), k))} ({sum(x['match'][k] for x in runs(L, r))}/5)" for r in (0, .05)]
        md.append(f"| {SC.LABEL[k]} | {T448.fmt(k, V[L]['t448'][k])} | " + " | ".join(cells) + " |")

md += ["", "## Verdict", "",
       f"- Drift matched: A {res['drift_matched']['A']}/5, B {res['drift_matched']['B']}/5.",
       f"- Lowest recovery at r = .05: {min(x['recovered'] for L in 'AB' for x in runs(L, .05)):.2%}.",
       f"- Verdict: **{res['verdict']}**", "", "## Reading", "",
       "- Fresh seeds repeat T512's exploratory drift. Unrevised tables on the same seeds give none, so the revision makes it.",
       "- Drift matching is a threshold (rho >= .1, p < .01), not closeness. Seeds span rho +.20 to +.44.",
       "- The price is coupling: edge MI excess and the T448 edge and R traits fall, and B's split share drops.",
       "- Near-repeats stay negative, as at r = 0. Median T448 misses rise from 4 to 5 in A and from 3 to 5 in B.",
       "- Limits: the rule and r were chosen on T512's exploratory runs, on the same plaintext and target. New seeds test",
       "  only the card draws and revisions. The scribe is also given the manuscript's quire boundaries.",
       "", "Graph: `t522.svg` (`scripts/t522_graph.py`)."]
(out / "t522.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
