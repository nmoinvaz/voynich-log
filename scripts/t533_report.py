"""Write t533.md from t533.json. Usage: t533_report.py REPO BIBLES WORK DL OUTDIR (results/t533)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

out = Path(sys.argv[5]); R = json.loads((out / "t533.json").read_text())
V, h, med = R["voynich"], R["chosen"], statistics.median
runs = {L: [R["verdict_runs"][f"{L}|{h}|{s}"] for s in range(600, 605)] for L in "BA"}
GATES = list(V["B"]["gates"])


def cells(x):
    g, s = x["gates"], x.get("slot")
    return (f"{x['t448']['drift'][0]:+.3f} | {x['near']:+.1%} | {x['split']:.1%} | {g['edge']:+.3f} | {g['single']:.1%} | "
            f"{g['h1c']:.3f} / {g['h1g']:.3f} | {g['h2c']:.3f} / {g['h2g']:.3f} | {g['tokens']:,} | {s['tok_R']:.1f} / {s['typ_R']:.1f}")


md = ["## T533: edge-keeping quire revisions plus the nearest-card habit", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.",
      "Plan: plan.md. Controls: controls.md.",
      f"Chart -> card (the habit, h {h}, may take the card's place) -> that quire's revised tables -> modifier -> fusion. r .05.", "",
      f"### Each verdict seed, h {h}", "",
      "| Section | Seed | Drift rho (p) | Near-repeat | Split share | Edge MI excess | Singletons | H1 chars / glyphs | h2 chars / glyphs | Tokens | Slot-regular tok / typ | Reader | T448 missed |",
      "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
for L in "BA":
    v = V[L]
    md.append(f"| {L} | Voynich | " + cells(v).replace(" | ", f" ({v['t448']['drift'][1]:.3f}) | ", 1) + " | - | - |")
    for i, x in enumerate(runs[L]):
        md.append(f"| {L} | {600 + i} | " + cells(x).replace(" | ", f" ({x['t448']['drift'][1]:.3f}) | ", 1)
                  + f" | {x['recovered']:.2%} | {len(x['misses'])}: {', '.join(x['misses']) or 'none'} |")
for L in "BA":
    md += ["", f"### T448 traits, section {L}", "",
           "| Trait | Voynich | " + " | ".join(str(600 + i) for i in range(5)) + " | Matched |", "|---|" + "---:|" * 7]
    for k in T448.KEYS:
        t = V[L]["t448"][k]
        md.append(f"| {SC.LABEL[k]} | {T448.fmt(k, t)} | " + " | ".join(
            T448.fmt(k, x["t448"][k]) + ("" if k not in x["misses"] else " *") for x in runs[L])
            + f" | {sum(k not in x['misses'] for x in runs[L])}/5 |")
    md.append("")
    md.append("\\* = missed.")
md += ["", "## Verdict", "",
       f"- Median T448 misses: B {R['median_misses']['B']:g} (favored needs <= 2, refuted at >= 5), A {R['median_misses']['A']:g} (favored needs <= 4).",
       f"- Lowest recovery over the ten verdict texts: {min(x['recovered'] for r in runs.values() for x in r):.2%}.",
       f"- Verdict: **{R['verdict']}**", "", "Graph: `t533.svg` (`scripts/t533_graph.py`).", "", "## Reading", "",
       "- The two changes add up: B misses fall to a median of 1, against 3 for T530 and T525 card, and held-out A to 2.",
       "- Near-repeats: B median +31.4% against +29.4%, matched 4/5. A median +45.7% against +24.9%, matched 0/5.",
       "- Word types are too many: missed in 4/5 B seeds and 5/5 A seeds. T530's B matched this trait on all five seeds.",
       "- Split share is further from the Voynich than before: B 24.6% against 41.2%, A 9.3% against 33.2%.",
       "- h2 stays high (B 2.229 against 1.996 on chars), and A's slot-regular type share is 59.8% against 50.4%.",
       "- h .4 is the top of the grid and was chosen at a fit near-repeat of +21.8%; the verdict seeds came out higher.",
       "- Limits: one plaintext, the scribe is given the manuscript's quire boundaries, both parts were picked knowing what",
       "  they fixed, and the models in the graph ran on different seeds."]
(out / "t533.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
