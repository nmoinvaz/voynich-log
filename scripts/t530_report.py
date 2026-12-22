"""results/t530/t530.md from t530.json. Usage: t530_report.py RESULTS_DIR (results/t530)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True

out = Path(sys.argv[1]); res = json.load(open(out / "t530.json"))
ARMS = [("r0", "r = 0"), ("t522", "T522 strict"), ("t530", "T530 edges kept")]
SEEDS = range(590, 595)
LABEL = {"edge": "Edge MI excess", "R": "R (edge / within-word)", "reset": "Line reset (across / within)",
         "wordmi": "Word-pair MI excess", "near": "Near-repeat excess", "oneedit": "Types with a one-edit neighbor",
         "halves": "Halves MI / entropy", "drift": "Vocabulary drift", "types": "Types per 10k tokens", "MF": "End lock MF",
         "CV": "Word-length CV (signs)", "Rlast": "Last-sign share R_last"}


def five(a, L): return [res["runs"][f"{a}|{L}|{s}"] for s in SEEDS]
def med(a, L, f): return statistics.median(map(f, five(a, L)))


md = ["## T530: revisions that keep each spelling's first and last glyph", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.",
      "Plan: plan.md. Count and controls: controls.md. T522's strict arm on the same seeds is descriptive.",
      "", "### Drift, coupling and reader, each seed", "",
      "| Section | Seed | " + " | ".join(f"{n}: rho (p) / edge / read" for _, n in ARMS) + " |", "|---|---:|" + "---:|" * 3]
for L in "AB":
    for s in SEEDS:
        cells = []
        for a, _ in ARMS:
            x = res["runs"][f"{a}|{L}|{s}"]; rho, p = x["t448"]["drift"]
            cells.append(f"{rho:+.3f} ({p:.3f}) / {x['gates']['edge']:+.3f} / {x['recovered']:.2%}")
        md.append(f"| {L} | {s} | " + " | ".join(cells) + " |")
md += ["", "### Medians of five seeds", "",
       "| Section | Text | Edge MI excess | Against r = 0 | Drift rho | Drift matched | Split share | Singletons | h2 chars / glyphs | Near-repeat | T448 missed |",
       "|---|---|" + "---:|" * 9]
for L in "AB":
    V = res["voynich"][L]; g = V["gates"]
    md.append(f"| {L} | Voynich | {g['edge']:+.3f} | - | {V['t448']['drift'][0]:+.3f} | - | {V['split']:.1%} | {g['single']:.1%} | "
              f"{g['h2c']:.3f} / {g['h2g']:.3f} | {V['near']:+.1%} | - |")
    for a, n in ARMS:
        e = med(a, L, lambda x: x["gates"]["edge"]); base = med("r0", L, lambda x: x["gates"]["edge"])
        md.append(f"| {L} | {n} | {e:+.3f} | {'-' if a == 'r0' else f'{e / base - 1:+.1%}'} | {med(a, L, lambda x: x['t448']['drift'][0]):+.3f} | "
                  f"{sum(x['match']['drift'] for x in five(a, L))}/5 | {med(a, L, lambda x: x['split']):.1%} | {med(a, L, lambda x: x['gates']['single']):.1%} | "
                  f"{med(a, L, lambda x: x['gates']['h2c']):.3f} / {med(a, L, lambda x: x['gates']['h2g']):.3f} | {med(a, L, lambda x: x['near']):+.1%} | "
                  f"{med(a, L, lambda x: sum(not v for v in x['match'].values())):g} |")
for L in "AB":
    md += ["", f"### T448 traits, section {L}: median, and seeds matching", "",
           "| Trait | Voynich | " + " | ".join(n for _, n in ARMS) + " |", "|---|---:|" + "---:|" * 3]
    for k in LABEL:
        def show(v):
            if k == "drift": return f"{v[0]:+.2f}, p {v[1]:.3f}"
            if k in ("near", "oneedit"): return f"{v:+.1%}" if k == "near" else f"{v:.1%}"
            return f"{v:,.0f}" if k == "types" else f"{v:.3f}"
        cells = []
        for a, _ in ARMS:
            v = [med(a, L, lambda x: x["t448"][k][i]) for i in (0, 1)] if k == "drift" else med(a, L, lambda x: x["t448"][k])
            cells.append(f"{show(v)} ({sum(x['match'][k] for x in five(a, L))}/5)")
        md.append(f"| {LABEL[k]} | {show(res['voynich'][L]['t448'][k])} | " + " | ".join(cells) + " |")
ch = res["edge_change"]["t530"]; n = res["drift_matched"]["t530"]
md += ["", "## Verdict", "", f"- Drift matched: A {n['A']}/5, B {n['B']}/5.",
       f"- Median edge excess against r = 0: A {ch['A']:+.1%}, B {ch['B']:+.1%} (bar: within 10%).",
       f"- Lowest recovery, all arms: {min(x['recovered'] for x in res['runs'].values()):.2%}.",
       f"- Verdict: **{res['verdict']}**", "", "Graph: `t530.svg` (`scripts/t530_graph.py`).", "",
       "## Reading", "",
       "- Keeping each entry's first and last glyph keeps the unrevised tables' coupling and still gives drift.",
       "- T522's strict arm on the same seeds loses coupling, so changed edges are what cost it in T522.",
       "- Edge-keeping leaves about a fifth of draws without a legal edit, so T530 makes fewer changes than T522. Its median",
       "  drift rho is lower than T522's in both sections; matching is a threshold, not closeness.",
       "- The T448 edge trait, measured differently from gates.py, matches B 5/5 but A only 2/5 (r = 0: 4/5).",
       "- Near-repeats stay negative and word types in A stay too many, as at r = 0.",
       "- Limits: one plaintext, one target, and the scribe is given the manuscript's quire boundaries."]
(out / "t530.md").write_text("\n".join(md) + "\n")
