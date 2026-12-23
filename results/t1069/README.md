# T1069: replay of T510

**supported.** The committed T510 scripts, run unchanged, reproduce every decisive number. All 10 texts and 10 count
files are byte-identical. The refuted verdict of T510 comes out again.

One reported number that is not decisive differs: the B walk's drift p value, .453 against .448. It depends on
Python's hash seed, which the old script does not fix.

## Files

Full replay, no subset. `replay/t510/` against `results/t510/`:

| File | Result |
|---|---|
| 10 `*.lines.jsonl`, 10 `*.counts.json`, `t510.svg` | byte-identical |
| `t510.md` | line 88 differs (below); the logged file also has two hand-written sections, lines 95-114 |
| `t510.log` | the same line, line 94 |
| `t510.json` | 876 values, 43 differ, all of them drift rho or p |

## Numbers

| Number | Logged | Replayed | Match |
|---|---|---|---|
| Controls: k 0 texts against T501, A and B | 5/5, 5/5 | 5/5, 5/5 | yes |
| Legality, control, grid and B runs | pass | pass | yes |
| Core chart: endings; usable rows A, B | 81; 198/198, 198/198 | same | yes |
| A word-pair MI, k 0/.25/.5/.75/1 | +.010/+.012/+.013/+.023/+.034 | same | yes |
| A near-repeats, same k | +29.5/+29.4/+26.5/+30.6/+27.8% | same | yes |
| A edge excess, same k | +.141/+.135/+.134/+.137/+.141 | same | yes |
| A misses, same k | 3/3/3/3/3 | same | yes |
| B k 1: word-pair MI, near, edge, misses | +.111, +27.3%, +.235, 2 | same | yes |
| Singletons at k 1, A, B | 55.8%, 45.3% | same | yes |
| Gates and T448 trait tables, except one cell | `t510.md` | same | yes |
| B walk drift, median of 5 seeds: rho, p | +.00, .448 | +.00, .453 | p no |
| Words with a prefix, k 1: B, A | 50.6%, 33.9% | 50.6%, 33.9% (seed 455) | yes |
| Words with a prefix, k 0: B, A | 43.9%, 28.7% | 43.9%, 28.7% (seed 455) | yes |
| Quoted from T501 and T505: B misses 4 and 5; T505 A edge +.296 | as logged | same in their result files | yes |
| Verdict | refuted | refuted | yes |

Row F576 holds only numbers from this table, and all match.

## The drift difference

- `results/t510/t510.md:88`: `+0.00, p 0.448`; `results/t1069/replay/t510/t510.md:88`: `+0.00, p 0.453`.
- The test ranks Jensen-Shannon distances between pages (`scripts/t177_183.py`, `drift`). The differences suggest that
  the order of a set changes the last digits of a distance, and so how near-ties rank.
- `drift_hashseed.txt`: on the logged texts, hash seeds 0-7 give a B median p of .4428 to .4527. Seeds 0, 1 and 6
  round to the logged .448.
- Drift rho stays below .1 in every run, so no miss count or verdict can change.

## Note on the prefix shares

The logged shares are those of seed 455, not a median (A at k 1 has median 33.0%, seed 455 33.9%; A at k 0 28.4%
and 28.7%). The T510 text does not say which. The split is `t455_table_walk.parts`. No committed T510 script
prints these numbers.

## Commands

From the worktree root (origin/main 8dfe3805), research checkout 816e49d8, data `~/Source/voynich-log/dl`, Python
3.14.7 with numpy, `nice -n 10`, one worker.

| Command | Exit |
|---|---:|
| `bash scripts/t1069_run.sh SCRATCH`: `t510_suffix_chart.py` | 0 |
| same: `t510_graph.py` | 0 |
| `PYTHONHASHSEED=0..7 python -P -s -B scripts/t1069_drift.py RESEARCH DL` | 0 each |
| `python -I -B scripts/t1069_prefix_parse.py RESEARCH DL` | 0 |

No old script was patched or copied. `scripts/t1069_one_worker.py` cuts the pool from 2 workers to 1.
`replay/t501` is a link to `results/t501`. The replay took about 20 minutes of wall time on a loaded machine, against
the 2 minutes planned.
