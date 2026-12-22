"""T563 tables from t563.json. Usage: t563_report.py OUTDIR (results/t563)"""
import json, statistics as st, sys
from pathlib import Path
out = Path(sys.argv[1]); R = json.load(open(out / "t563.json")); V = R["voynich"]
D, S = (0.0, .05, .1, .2), range(780, 785)
g = lambda L, p, s: R["runs"][f"{L}|{p}|{s}"]
md = ["## T563: registered rerun of the inner pen-lift dose test", "",
      "Seeds 780-784, reader bar 98.5%, T562's rule. Plan: `plan.md`. Controls: `controls.md`.", "",
      f"Verdict: **{R['verdict']}**. All controls pass; all 40 texts read at least "
      f"{min(x['recovered'] for x in R['runs'].values()):.2%}.", "",
      "### Spearman rho of p_h against each measure, 20 points per section", "",
      "| Section | Edge (gates) | R | Split share | Edge (T448), not in rule |", "|---|---:|---:|---:|---:|"]
for L in "BA": md.append(f"| {L} | " + " | ".join(f"{R['rho'][L][k]:.3f}" for k in ("edge", "R", "split", "edge_t448")) + " |")
for L in "BA":
    md += ["", f"### Section {L}, medians over 5 seeds", "",
           "| Text | p_h | Edge (gates) | R | Split share | Reader (min) |", "|---|---|---:|---:|---:|---:|",
           f"| Voynich {L} | - | {V[L]['gates']['edge']:+.3f} | {V[L]['t448']['R']:.3f} | {V[L]['split']:.1%} | - |"]
    for p in D:
        xs = [g(L, p, s) for s in S]
        m = lambda f: st.median(f(x) for x in xs)
        md.append(f"| median | {p} | {m(lambda x: x['gates']['edge']):+.3f} | {m(lambda x: x['t448']['R']):.3f} | "
                  f"{m(lambda x: x['split']):.1%} | {min(x['recovered'] for x in xs):.2%} |")
md += ["", "### Per-seed change p_h 0 to .2", "", "| Section | Seed | Edge | R | Split share | Rises at every dose (all 3) |", "|---|---|---:|---:|---:|---|"]
for L in "BA":
    for s in S:
        v = lambda p, k: {"edge": g(L, p, s)["gates"]["edge"], "R": g(L, p, s)["t448"]["R"], "split": g(L, p, s)["split"]}[k]
        mono = all(v(D[i + 1], k) > v(D[i], k) for k in ("edge", "R", "split") for i in range(3))
        md.append(f"| {L} | {s} | {v(.2,'edge')-v(0.0,'edge'):+.3f} | {v(.2,'R')-v(0.0,'R'):+.3f} | {v(.2,'split')-v(0.0,'split'):+.1%} | {'yes' if mono else 'no'} |")
(out / "t563.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
