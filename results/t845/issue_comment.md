## T845 verdict: refuted

Both held-out medians are below .30 under the predeclared rule. Only project-generated ciphers were used; no Voynich text was solved.

| Cell | Frozen arm | Seed 0 | Seed 1 | Seed 2 | Median |
|---|---|---:|---:|---:|---:|
| Tune: T580 B seed 900 | E8 | .126 | .146 | .109 | **.126** |
| Held-out: T535 B seed 610 | E8 | .048 | .090 | .072 | **.072** |
| Held-out: T580 Pliny B | E8 | .073 | .083 | .068 | **.073** |

E2 ran only because E8 missed .60 on the tune cell. Its tune median was .109, so E8 was frozen with no further variants. The source and binary hashes were committed before the held-out runs.

The reproduction gate passed exactly. Positive-rate compatibility, the synthetic global optimum and work accounting also passed. All 12 solves stayed within the 512,000,000-work-unit cap; the largest used 1.906 times the baseline budget.

Candidate coverage was .872–.934, but final split match stayed near its starting value. On Pliny, blind states scored 7,495–9,582 nats above truth-pinned states while reading only .068–.083, so a higher objective did not imply a better reading there.

Full per-seed accuracy, split match, candidate coverage, objective gaps, budgets and timings: [report](https://github.com/nmoinvaz/voynich-log/blob/runs/i448-t845/results/t845/report.md). Raw measurements: [runs.jsonl](https://github.com/nmoinvaz/voynich-log/blob/runs/i448-t845/results/t845/runs.jsonl).
