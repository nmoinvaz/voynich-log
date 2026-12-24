"""T1796 gate: controls on Latin only. Computes no Voynich value and no other language's."""
import sys
import t1796_lib as S
from t1796_lib import F, T

T.self_test()
S.self_test()
latin = T.lines_of("Latin")

raw = T.section(latin)
assert raw["types"] == 2851, "Latin as written differs from T1787"
runs = [F.uneven(latin, *S.TRUE, s) for s in T.SEEDS]
med = T.median(runs)
assert (med["types"], round(med["one"], 4), round(med["link"], 4)) == (4106, .6740, .1270), ("forecast row differs", med)

targets = [F.uneven(latin, *S.TRUE, s) for s in T.TARGET_SEEDS]
positive = [T.match(med, t) for t in targets]
negative = [T.match(raw, t) for t in targets]
spread = {k: max(r[k] for r in runs) - min(r[k] for r in runs) for k in T.STATS}
tol = {k: min(T.tolerance(t)[k] for t in targets) for k in T.STATS}
first = T.tolerance(targets[0])
published = {k: min(T.tolerance(T.published(x))[k] for x in ("IT A", "IT B")) for k in T.STATS}
power = {k: spread[k] < tol[k] for k in T.STATS}
positive_ok, negative_ok, power_ok = all(positive), not any(negative), all(power.values())
ok = positive_ok and negative_ok and power_ok

grid = {}
for p, n in S.GRID:
    x = F.setting(latin, p, n)
    grid[S.label(p, n)] = dict(x, targets=sum(T.match(x, t) for t in targets))

yn = lambda b: "yes" if b else "no"
word = lambda b: "passed" if b else "failed"
row = lambda name, x: f"| {name} | {x['types']} | {x['one']:.4f} | {x['link']:.4f} |"
md = ["# T1796 gate\n", f"**{'passed' if ok else 'control-failed'}**\n",
      "## Controls\n", "| Control | Value | Bar | Result |", "|---|---:|---:|---|",
      f"| Positive: targets matched by Latin p .7 n 4 | {sum(positive)} | 5 | {word(positive_ok)} |",
      f"| Negative: targets matched by Latin as written | {sum(negative)} | 0 | {word(negative_ok)} |"]
md += [f"| Power: {k} spread | {spread[k]:.4f} | below {tol[k]:.4f} | {word(power[k])} |" for k in T.STATS]
md += ["\n## Targets and the runs behind them\n", "| Run | Types | One-off share | Link | Matches |",
       "|---|---:|---:|---:|---|"]
md += [row(f"target, seed {s}", t) + f" matched by p .7 n 4: {yn(a)}; by Latin as written: {yn(b)} |"
       for s, t, a, b in zip(T.TARGET_SEEDS, targets, positive, negative)]
md += [row(f"p .7 n 4, seed {s}", r) + " |" for s, r in zip(T.SEEDS, runs)]
md += [row("p .7 n 4, median", med) + " |", row("Latin as written", raw) + " |"]
md += ["\n## Other power tolerances (not deciding)\n",
       "| Statistic | Spread | Around the first target | Narrower of IT2a A and B |", "|---|---:|---:|---:|"]
md += [f"| {k} | {spread[k]:.4f} | {first[k]:.4f} | {published[k]:.4f} |" for k in T.STATS]
md += ["\n## Every setting against the targets (not deciding)\n",
       "| Setting | Types | One-off share | Link | Targets matched |", "|---|---:|---:|---:|---:|"]
md += [row(k, x) + f" {x['targets']} of 5 |" for k, x in grid.items()]
S.write("gate", dict(ok=ok, positive_ok=positive_ok, negative_ok=negative_ok, power_ok=power_ok, raw=raw,
                     median=med, seeds=runs, targets=targets, positive=positive, negative=negative, spread=spread,
                     tolerance=tol, tolerance_first=first, tolerance_it2a=published, grid=grid), md)
print("\n".join(md))
sys.exit(0)
