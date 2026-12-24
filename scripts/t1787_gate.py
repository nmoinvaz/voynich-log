"""T1787 gate: controls on Latin only. Computes no Voynich value."""
import sys
import t1787_lib as T

T.below_normal()
T.self_test()
latin = T.lines_of("Latin")
runs = {n: [T.spelled(latin, n, s) for s in T.SEEDS] for n in T.NS}
med = {n: T.median(r) for n, r in runs.items()}
assert med[1]["types"] == 2851, "Latin n 1 differs from explore.md"
secs = {k: T.published(k) for k in ("IT A", "IT B", "ZL A", "ZL B")}

positive = []
for seed in T.TARGET_SEEDS:
    target = T.spelled(latin, 3, seed)
    positive.append(dict(seed=seed, target=target, n3=T.match(med[3], target), n1=T.match(med[1], target),
                         matching_n=[n for n in T.NS if T.match(med[n], target)]))
positive_ok = all(p["n3"] and not p["n1"] for p in positive)

negative = {k: T.hits(med[1], s) for k, s in secs.items()}
negative_ok = not any(all(negative[k].values()) for k in ("IT A", "IT B"))

spread = {s: max(r[s] for r in runs[3]) - min(r[s] for r in runs[3]) for s in T.STATS}
tol = {s: min(T.tolerance(secs[k])[s] for k in ("IT A", "IT B")) for s in T.STATS}
power = {s: spread[s] < tol[s] for s in T.STATS}
strict = {s: spread[s] < tol[s] / 2 for s in T.STATS}
power_ok = all(power.values())
ok = positive_ok and negative_ok and power_ok

yn = lambda b: "yes" if b else "no"
row = lambda name, x: f"| {name} | {x['types']} | {x['one']:.4f} | {x['link']:.4f} |"
md = ["# T1787 gate\n", f"**{'passed' if ok else 'control-failed'}**\n",
      "## Latin, median of 5 seeds\n", "| n | Types | One-off share | Link |", "|---|---:|---:|---:|"]
md += [row(n, med[n]) for n in T.NS]
md += ["\n## Positive control: held-out Latin with 3 spellings\n",
       f"Bar: n 3 matches and n 1 does not, for 5 of 5 targets. **{'passed' if positive_ok else 'failed'}**\n",
       "| Target seed | Types | One-off share | Link | n 3 matches | n 1 matches | All n that match |",
       "|---|---:|---:|---:|---|---|---|"]
md += [row(p["seed"], p["target"]) + f" {yn(p['n3'])} | {yn(p['n1'])} | {', '.join(map(str, p['matching_n']))} |"
       for p in positive]
md += ["\n## Negative control: Latin at n 1 against the sections\n",
       f"Bar: matches neither IT2a section. **{'passed' if negative_ok else 'failed'}** "
       "Section values are those in results/t1776/score.json; ZL3b is not deciding.\n",
       "| Section | Types | One-off share | Link | Types in band | One-off in band | Link in band | Matches |",
       "|---|---:|---:|---:|---|---|---|---|"]
md += [row(k, s) + " " + " | ".join(yn(negative[k][x]) for x in T.STATS) + f" | {yn(all(negative[k].values()))} |"
       for k, s in secs.items()]
md += ["\n## Power: seed spread of Latin at n 3\n",
       f"Spread is the largest less the smallest of 5 seeds. Tolerance is the narrower of IT2a A and B. **{'passed' if power_ok else 'failed'}**\n",
       "| Statistic | Spread | Tolerance | Below the tolerance (deciding) | Below half of it (other reading) |",
       "|---|---:|---:|---|---|"]
md += [f"| {s} | {spread[s]:.4f} | {tol[s]:.4f} | {yn(power[s])} | {yn(strict[s])} |" for s in T.STATS]
T.write("gate", dict(ok=ok, positive_ok=positive_ok, negative_ok=negative_ok, power_ok=power_ok, latin=med,
                     latin_n3_seeds=runs[3], positive=positive, negative=negative, spread=spread, tolerance=tol,
                     strict=strict), md)
print("\n".join(md))
sys.exit(0)
