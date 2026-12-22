"""T554 report from t554.json. Usage: t554_report.py OUTDIR (results/t554)"""
import json, statistics, sys
from pathlib import Path

out = Path(sys.argv[1]); R = json.loads((out / "t554.json").read_text()); V, VS = R["voynich"], R["voynich sheet"]
ARMS = (("t535", "T535: per quire, binding order", range(610, 615)), ("sheet", "T554: per sheet, shuffled stack", range(740, 745)),
        ("stack", "per quire, shuffled stack (descriptive)", range(740, 745)))
KEYS = list(V["B"]["t448"])
med = statistics.median
run = lambda a, L, s: R["runs"][f"{a}|{L}|{s}"]
book = lambda a, s: R["books"][f"{a}|{s}"]
inside = lambda x: -16.59 <= x <= -7.72

md = ["## T554: tables revised per sheet, not per quire", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. Plan: `plan.md`; controls: `controls.md`.",
      "", "### Sheet map (d2 x 1000, one book = A plus B per seed)", "",
      "| Text | Seed | Partner excess | inside -16.59 to -7.72 | Nesting slope | Partner A / B | Slope A / B |", "|---|---:|---:|---|---:|---:|---:|",
      f"| Voynich | - | {VS['partner']:+.2f} | yes | {VS['slope']:+.3f} | {VS['partner_A']:+.2f} / {VS['partner_B']:+.2f} | {VS['slope_A']:+.2f} / {VS['slope_B']:+.2f} |"]
for a, name, seeds in ARMS:
    for s in seeds:
        x = book(a, s)
        md.append(f"| {name} | {s} | {x['partner']:+.2f} | {'yes' if inside(x['partner']) else 'no'} | {x['slope']:+.3f} | "
                  f"{x['partner_A']:+.2f} / {x['partner_B']:+.2f} | {x['slope_A']:+.2f} / {x['slope_B']:+.2f} |")
    md.append(f"| **{name}** | median | {med(book(a, s)['partner'] for s in seeds):+.2f} | {sum(inside(book(a, s)['partner']) for s in seeds)}/5 | "
              f"{med(book(a, s)['slope'] for s in seeds):+.3f} | {med(book(a, s)['partner_A'] for s in seeds):+.2f} / "
              f"{med(book(a, s)['partner_B'] for s in seeds):+.2f} | - |")


def row(name, seed, x):
    g, t = x["gates"], x["t448"]
    miss = x.get("misses")
    return (f"| {name} | {seed} | " + (f"{x['recovered']:.2%}" if "recovered" in x else "-") +
            f" | {t['drift'][0]:+.3f} (p {t['drift'][1]:.3f}) | {g['edge']:+.3f} | {t['edge']:+.3f} | {g['single']:.1%} | "
            f"{g['h1c']:.3f} / {g['h1g']:.3f} | {g['h2c']:.3f} / {g['h2g']:.3f} | {g['tokens']:,} | "
            + ("- |" if miss is None else f"{len(miss)}: {', '.join(miss)} |"))


for L in "BA":
    md += ["", f"### Section {L}: reader, drift, gates and misses", "",
           "| Text | Seed | Reader | Drift rho | Edge excess (gates) | Edge (T448) | Singletons | H1 chars / glyphs | h2 chars / glyphs | Tokens | T448 missed |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|", row(f"Voynich {L}", "-", V[L])]
    md += [row(name, s, run(a, L, s)) for a, name, seeds in ARMS for s in seeds]
for L in "BA":
    md += ["", f"### Section {L}: the 12 T448 traits (x marks a miss)", "",
           "| Text | Seed | " + " | ".join(KEYS) + " |", "|---|---:|" + "---:|" * len(KEYS)]
    fmt = lambda k, v: f"{v[0]:+.3f}" if k == "drift" else f"{v:,.0f}" if k == "types" else f"{v:+.3f}"
    md.append(f"| Voynich {L} | - | " + " | ".join(fmt(k, V[L]["t448"][k]) for k in KEYS) + " |")
    md += [f"| {name} | {s} | " + " | ".join(fmt(k, run(a, L, s)["t448"][k]) + (" x" if k in run(a, L, s)["misses"] else "") for k in KEYS) + " |"
           for a, name, seeds in ARMS for s in seeds]
md += ["", "### Medians", "", "| Text | Section | Median misses | Drift matched | Edge excess (gates) |", "|---|---|---:|---:|---:|"]
md += [f"| {name} | {L} | {med(len(run(a, L, s)['misses']) for s in seeds):g} | {sum('drift' not in run(a, L, s)['misses'] for s in seeds)}/5 | "
       f"{med(run(a, L, s)['gates']['edge'] for s in seeds):+.3f} |" for a, name, seeds in ARMS for L in "BA"]
r = R["rule"]
md += ["", "## Verdict", "",
       f"- Partner excess inside the Voynich interval: {r['partner inside, seeds']}/5 seeds (needs 3).",
       f"- Nesting slope below +6.47: {r['slope below nesting, seeds']}/5 seeds (needs 5).",
       f"- Drift matches: A {r['drift matches']['A']}/5, B {r['drift matches']['B']}/5 (needs 3).",
       f"- Median misses: B {r['median misses']['B']:g} (at most 1), A {r['median misses']['A']:g} (at most 2).",
       f"- Lowest recovery over the ten verdict texts: {min(run('sheet', L, s)['recovered'] for L in 'AB' for s in range(740, 745)):.2%}.",
       f"- Verdict: **{R['verdict']}**"]
(out / "t554.md").write_text("\n".join(md) + "\n")
print("\n".join(md))
