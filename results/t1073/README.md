# T1073: replay of T513

supported

Every decisive number reproduces. 21 of 24 files are byte-identical, including the 20 text and layout files and the svg.
The other three (t513.json, t513.md, t513.log) differ only in the vocabulary drift trait, rho and its permutation p. That
trait depends on Python's hash order. No verdict, pass mark, miss count or rule input changes. Full replay, no subset.

## Commands

| Command | Exit |
|---|---:|
| `sh scripts/t1073_replay.sh OUTDIR`, step `t1073_run.py t513_core_chart.py ...` | 0 |
| same, step `t513_graph.py OUTDIR/t513` | 0 |
| `t1073_compare.py results/t513 results/t1073/replay` | 0 |
| `t1073_rescore.py` (same four arguments as t513_core_chart.py) | 0 |
| `PYTHONHASHSEED=0..3 python -B t1073_hashseed.py results/t513/k050_A.lines.jsonl results/t513/k050_A.layout.json` | 0 |

The plan holds the full argument lists. Python ran as `nice -n 10 uv run -q --no-project --with numpy python -I -B`,
one process at a time. The hash-order check drops `-I`, which would ignore PYTHONHASHSEED. No old script was changed or
copied. `t1073_run.py` holds the pool to one worker. The replay took about 14 minutes of wall time.

## F618

| F618 number | logged | replayed | match |
|---|---|---|---|
| A MI at k 0 to 1 | +.010/+.018/+.058/+.128/+.234 | +.010/+.018/+.058/+.128/+.234 | yes |
| A edge at k 0 to 1 | +.141/+.315/+.600/+.975/+1.512 | +.141/+.315/+.600/+.975/+1.512 | yes |
| A misses at k 0 to 1 | 3/6/4/5/5 | 3/6/4/5/5 | yes |
| A singletons, k 0 to k 1 | 61.3 to 53.5% | 61.3 to 53.5% | yes |
| Voynich A MI, edge | +.060, +.138 | +.060, +.138 | yes |
| T510 best A MI (from t510.json) | +.034 | +.034 | yes |
| B k .5 MI, edge, misses | +.045, +.507, 6 | +.045, +.507, 6 | yes |
| Voynich B MI, edge | +.082, +.250 | +.082, +.250 | yes |
| chosen k, verdict | 0.5, refuted | 0.5, refuted | yes |
| k 0 texts, A and B, against T501 | byte-identical | 5 of 5 each | yes |
| k 1, new link off, against T510 | byte-identical | 5 of 5 each | yes |
| all words legal | pass | pass | yes |
| A seed 456 at k .5, missed traits | edge, R, drift | edge, R, drift | yes |

## results/t513

| Compared | Logged | Replayed | Match |
|---|---|---|---|
| text and layout files (k050, A and B) | 20 files | 20 byte-identical | yes |
| t513.svg | 1 file | byte-identical | yes |
| t513.json values | all | all equal but 69 drift rho and p values | no, drift only |
| t513.md lines 1-122 (script-written) numbers | 733 | 726 equal | no, 7 drift p |
| t513.log lines | 136 | 134 equal | no, 2 drift rows |

t513.md lines 123-150 were written by hand. Their 26 numbers appear in the replayed report, except `+.034` (T510's value,
equal to the one in results/t510/t510.json) and `.15` twice (the script's junction rate for A).

## Differences

Vocabulary drift p, medians of five seeds. The rho shown to two decimals is the same in every cell.

| Place (results/t513/t513.md and replay) | Layout | k | Logged p | Replayed p |
|---|---|---:|---:|---:|
| line 64 | A | 0 | .363 | .358 |
| line 64 | A | .5 | .577 | .582 |
| line 64 | A | .75 | .657 | .662 |
| line 64 | A | 1 | .358 | .368 |
| line 114 | B | 0 | .592 | .597 |
| line 114 | B | .25 | .368 | .363 |
| line 114 | B | .5 | .473 | .458 |

In t513.json the largest gap is .0005 in rho and .015 in p. The same rows are t513.log lines 78 and 128.

Cause: `js` at scripts/t156_161.py:102 sums over `set(a) | set(b)`, so the float sums follow the hash order.
`drift` (scripts/t177_183.py:135) ranks those sums, and near ties change order. One committed text gives, under four hash
seeds (hashseed.txt):

```
PYTHONHASHSEED=0 rho -0.014962 p 0.6219
PYTHONHASHSEED=1 rho -0.015017 p 0.6219
PYTHONHASHSEED=2 rho -0.014744 p 0.6169
PYTHONHASHSEED=3 rho -0.014910 p 0.6169
```

A trait counts as drifting at rho >= .1 and p < .01. These values are far from both marks.

Smaller note: plan.md says 25 files are compared. results/t513 holds 25 files with plan.md, so 24 were compared.
