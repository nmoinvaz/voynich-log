"""Tables of T521 from t521.json. Usage: t521_report.py RESULTS_DIR (results/t521)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

out = Path(sys.argv[1]); R = json.load(open(out / "t521.json"))
V, best = R["voynich"], R["chosen"]
runs = lambda tag, L, h: [x for j, x in sorted(R[tag].items()) if j.split("|")[0] == L and float(j.split("|")[1]) == h]
med = statistics.median
FLOOR = {"edge": .02, "R": .02, "reset": .15, "wordmi": .01, "near": .05, "oneedit": .03, "halves": .03, "types": 300,
         "MF": .03, "CV": .03, "Rlast": .03}
LABEL = {"edge": "Edge MI excess", "R": "R (edge / within-word)", "reset": "Line reset (across / within)", "wordmi": "Word-pair MI excess",
         "near": "Near-repeat excess", "oneedit": "Types with a one-edit neighbor", "halves": "Halves MI / entropy",
         "drift": "Vocabulary drift (rho, p)", "types": "Types per 10k tokens", "MF": "End lock MF", "CV": "Word-length CV (signs)",
         "Rlast": "Last-sign share R_last"}


def match(k, v, t):
    if k == "drift": return (v[0] >= .1 and v[1] < .01) == (t[0] >= .1 and t[1] < .01)
    return abs(v - t) <= max(.25 * abs(t), FLOOR[k])


def fmt(k, v):
    if k == "drift": return f"{v[0]:+.2f}, p {v[1]:.3f}"
    if k == "near": return f"{v:+.1%}"
    if k == "oneedit": return f"{v:.1%}"
    if k == "types": return f"{v:,.0f}"
    if k in ("edge", "wordmi"): return f"{v:+.3f}"
    if k in ("MF", "CV", "Rlast"): return f"{v:.3f}"
    return f"{v:.2f}"


rows = [(f"Voynich {L}", V[L], None) for L in "BA"]
texts = [(L, h) for L in "BA" for h in (0, best)]
md = ["## T521: the scribe takes the spelling nearest the words he just wrote", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. W = 5.",
      f"Chosen on B (fit seeds 480-482): h = {best}. Cells are medians of seeds 530-534.", "",
      "### Fit on B, seeds 480-482", "", "| h | Near-repeat excess | Reader, lowest | Edge MI excess | Split share | T448 missed |", "|---:|---:|---:|---:|---:|---:|"]
for h in (0, .1, .25, .5, .75, 1.0):
    r = runs("fit", "B", h)
    md.append(f"| {h} | {med(x['near'] for x in r):+.1%} | {min(x['recovered'] for x in r):.2%} | {med(x['gates']['edge'] for x in r):+.3f} | "
              f"{med(x['split'] for x in r):.1%} | {med(len(x['misses']) for x in r):g} |")
md += ["", "### Verdict seeds", "", "| Text | Near-repeat excess | Seeds, lowest to highest | Reader, lowest | T448 missed |", "|---|---:|---:|---:|---:|",
       f"| Voynich B | {V['B']['near']:+.1%} | - | - | - |", f"| Voynich A | {V['A']['near']:+.1%} | - | - | - |"]
for L, h in texts:
    r = runs("verdict_runs", L, h); n = [x["near"] for x in r]
    md.append(f"| {L}, h {h} | {med(n):+.1%} | {min(n):+.1%} to {max(n):+.1%} | {min(x['recovered'] for x in r):.2%} | {med(len(x['misses']) for x in r):g} |")
md += ["", "### gates.py and split share", "", "| Text | Tokens | Edge MI excess | Singletons | Split share | H1 chars / glyphs | h2 chars / glyphs |",
       "|---" + "|---:" * 6 + "|"]
grow = lambda g, s: (f"{g['tokens']:,.0f} | {g['edge']:+.3f} | {g['single']:.1%} | {s:.1%} | {g['h1c']:.3f} / {g['h1g']:.3f} | "
                     f"{g['h2c']:.3f} / {g['h2g']:.3f}")
for L in "BA":
    md.append(f"| Voynich {L} | {grow(V[L]['gates'], V[L]['split'])} |")
    for h in (0, best):
        r = runs("verdict_runs", L, h)
        md.append(f"| {L}, h {h} | {grow({k: med(x['gates'][k] for x in r) for k in r[0]['gates']}, med(x['split'] for x in r))} |")
for L in "BA":
    md += ["", f"### T448 traits, layout {L}: median, and seeds matching", "", f"| Trait | Voynich | h 0 | h {best} |", "|---|---:|---:|---:|"]
    for k, label in LABEL.items():
        t = V[L]["t448"][k]; cells = []
        for h in (0, best):
            xs = [x["t448"][k] for x in runs("verdict_runs", L, h)]
            m = [med(x[i] for x in xs) for i in (0, 1)] if k == "drift" else med(xs)
            cells.append(f"{fmt(k, m)} ({sum(match(k, x, t) for x in xs)}/5)")
        md.append(f"| {label} | {fmt(k, t)} | " + " | ".join(cells) + " |")
    md.append("")
    md.append("Missed at h " + f"{best}: " + "; ".join(f"seed {530 + i}: {', '.join(x['misses']) or 'none'}" for i, x in enumerate(runs("verdict_runs", L, best))))
c = R["checks"]
md += ["", "## Verdict", "", f"- near-repeats within 25% of Voynich: B {'yes' if c['near within 25%']['B'] else 'no'}, held-out A {'yes' if c['near within 25%']['A'] else 'no'}",
       f"- median B T448 misses at most 3: {'yes' if c['B misses'] <= 3 else 'no'} ({c['B misses']})",
       f"- h with B near-repeat excess above 0 and the reader at 99% or more: {', '.join(map(str, c['h with near above 0'])) or 'none'}",
       f"- Verdict: {R['verdict']}"]
(out / "t521.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
