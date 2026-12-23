# supported: T507 reproduces exactly

Full replay of T507 on its own scripts, no subset, one worker. Every decisive number in F578 matches. All 23 data,
log and graph files of `results/t507/` are byte-identical. `t507.md` differs only in the Graph line and Reading section
that were added by hand after the script wrote it. No disagreement with the text was found.

## Acceptance

| Criterion | Result |
|---|---|
| Plan committed before any run | yes, 31a53108 (only the timing step had run) |
| Committed scripts run unchanged | yes, no patched copies; wrapper only limits the pool |
| Every number compared | 23 files by `cmp`, F578 numbers below |
| Verdict by the rule in #671 | supported |

## F578 numbers

| Number | Logged | Replayed | Match |
|---|---|---|---|
| A singletons at u 0 | .518 | .518 | yes |
| A singletons at u .05 | .561 | .561 | yes |
| A singletons at u .1 | .576 | .576 | yes |
| A singletons at u .2 | .622 | .622 | yes |
| A singletons at u .4 | .686 | .686 | yes |
| A singletons at u .8 | .757 | .757 | yes |
| A median misses at u 0 | 3 | 3 | yes |
| A median misses at u .05 | 3 | 3 | yes |
| A median misses at u .1 | 4 | 4 | yes |
| A median misses at u .2 | 6 | 6 | yes |
| A median misses at u .4 | 5 | 5 | yes |
| A median misses at u .8 | 6 | 6 | yes |
| types per 10k, lowest | 2,621 | 2,621 | yes |
| types per 10k, highest | 5,848 | 5,848 | yes |
| types per 10k at u .4 | 4,679 | 4,679 | yes |
| Voynich A singletons | .688 | .688 | yes |
| Voynich A types per 10k | 2,966 | 2,966 | yes |
| u with A singletons within 10% and misses <= 4 | none | none | yes |
| held-out B median misses | 6 | 6 | yes |
| held-out B median drift rho | +0.079 | +0.079 | yes |
| held-out B seeds with drift matched | 2 | 2 | yes |
| quire stock at u .4 A, first quire | 584 | 584 | yes |
| quire stock at u .4 A, last quire | 821 | 821 | yes |
| seed-455 A singletons, recounted from the saved text | .663 | .663 | yes |
| verdict | refuted | refuted | yes |
| u 0 texts identical to T503 | 10 | 10 | yes |
| harness, legality, progressive controls | pass | pass | yes |

27 of 27 match

## Commands

`scripts/t1068_run.sh <worktree>` runs the commands in `plan.md` from `~/Source/voynich-research` at 816e49d8, with
Python 3.14.7 and no extra packages. Outputs are in `results/t1068/replay/`.

| Command | Exit |
|---|---:|
| `t1068_run.py t507_coined.py` | 0 |
| `t507_graph.py` | 0 |
| `t1068_compare.py <worktree>` (`python3.14 -I -B`) | 0 |

The replay took 21 minutes of wall time (17:57:41 to 18:18:54, 2026-12-22) on a heavily loaded machine, under the
1 hour cap. `replay/t503` is a link to `results/t503/`, made by the wrapper and not committed.
