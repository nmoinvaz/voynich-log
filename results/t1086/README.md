# T1086: T576 replays on its own scripts

Issue #689. Rule fixed before running: the issue's; commands and scope in `plan.md`.

## Verdict: supported

Every decisive number of T576 and F655 reproduces exactly. The full replay ran, with no subset.

- `t576.json`, `t576.md` and `controls.md` are byte-identical. All 140 text and layout files equal `66bb3c7`'s.
- `run.log` has the same lines in another order (two pool workers). `t576.svg` differs in the host footnote only.
- The rerun verdict is refuted, as logged: rho B +.14 with concentration, -.90 with q share.

## One slip in T576's prose

The gamma1 - gamma2 concentration gap is written as .000015. It is .0000144570, which rounds to .000014.

| Where | Value |
|---|---|
| `results/t576/plan.md:33` | 0.000015 |
| `results/t576/t576.md:97` | 0.000015 |
| `scripts/t576_report.py:64` (typed into the text, not computed) | 0.000015 |
| `findings.csv:656` (F655) | .000015 |
| `results/t1086/replay/t576/t576.json:2517-2518`, same in `results/t576/t576.json` | 0.4279703499961225 - 0.4279558929615649 |

It is not a replay difference and decides nothing: the rule uses the unrounded values, and gamma1 still ranks above gamma2.
The likely cause is rounding twice (.0000145, then .000015). The old files are left as they are.

## Commands

From the worktree root, origin/main dcc0334b. `W` is a scratch folder.

| Command | Exit | Time |
|---|---:|---:|
| `scripts/t1086_time.py` with T576's argv (times only, before the plan) | 0 | |
| `scripts/t1086_run.sh W`: `t576_open_concentration.py` | 0 | 236 s |
| `scripts/t1086_run.sh W`: `t576_report.py` | 0 | under 1 s |
| `PYTHONHASHSEED=0 python3.14 -P -s -B scripts/t1086_compare.py W` | 0 | |

The full command lines are in `plan.md`. No script was patched or wrapped. `python3.14 -I` was not used, because the old
script asserts `PYTHONHASHSEED=0` is read from the environment.

Apple M5 Pro, macOS 27.2.1, Python 3.14.10. Two workers at nice 10. Solver commit 73d38a1c (built, not called).
`VOYNICH_APPROX` unset. T576 ran on an Apple M5, macOS 27.0.1.

## Files here

- `replay/t576/`: the replayed outputs under 100 kB, including the 70 layouts.
- `replay/texts.sha256`: hashes of all 70 texts and 70 layouts. The texts are not committed.
- `compare.md`: the compare script's output, repeated below.

## Every compared number

### Files

| File | Result | Same |
|---|---|---|
| t576.json | 1908 values (1708 numbers), 0 differ; bytes identical | yes |
| t576.json `runs` | 1610 numbers, 0 differ | yes |
| t576.json `concentration` | 6 numbers, 0 differ | yes |
| t576.json `q_share` | 6 numbers, 0 differ | yes |
| t576.json `cell` | 3 numbers, 0 differ | yes |
| t576.json `control` | 1 numbers, 0 differ | yes |
| t576.json `voynich` | 48 numbers, 0 differ | yes |
| t576.json `edge` | 14 numbers, 0 differ | yes |
| t576.json `rho_conc` | 2 numbers, 0 differ | yes |
| t576.json `rho_q` | 2 numbers, 0 differ | yes |
| t576.json `rho_conc_tied` | 2 numbers, 0 differ | yes |
| t576.json `t571_y` | 14 numbers, 0 differ | yes |
| controls.md | 8 lines, byte-identical | yes |
| t576.md | 100 lines, byte-identical | yes |
| t576.svg | 1 of 116 lines differ (lines 112), the host footnote only | yes |
| run.log | 150 and 150 lines, same set, order differs | yes |
| texts and layouts vs 66bb3c7 | 140 of 140 byte-identical (140 replayed) | yes |
| B seed 860 copies on main | 14 of 14 byte-identical | yes |

### Opening shares (plan.md)

| Number | T576 | Replay | Same |
|---|---|---|---|
| alpha cards | 44 | 44 | yes |
| alpha commonest openings | q 19, o 5, ch 4, d 4, l 4 | q 19, o 5, ch 4, d 4, l 4 | yes |
| alpha distinct openings | 12 | 12 | yes |
| alpha concentration | 0.329552 | 0.329552 | yes |
| alpha q share | 19 of 46 (41.3%) | 19 of 46 (41.3%) | yes |
| beta1 cards | 4 | 4 | yes |
| beta1 commonest openings | o 23, q 3, d 3, y 3, s 3 | o 23, q 3, d 3, y 3, s 3 | yes |
| beta1 distinct openings | 13 | 13 | yes |
| beta1 concentration | 0.360187 | 0.360187 | yes |
| beta1 q share | 3 of 46 (6.5%) | 3 of 46 (6.5%) | yes |
| beta2 cards | 1 | 1 | yes |
| beta2 commonest openings | o 23, d 5, q 4, l 4, s 4 | o 23, d 5, q 4, l 4, s 4 | yes |
| beta2 distinct openings | 9 | 9 | yes |
| beta2 concentration | 0.434853 | 0.434853 | yes |
| beta2 q share | 4 of 46 (8.7%) | 4 of 46 (8.7%) | yes |
| beta3 cards | 1 | 1 | yes |
| beta3 commonest openings | sh 15, o 10, d 5, y 4 | sh 15, o 10, d 5, y 4 | yes |
| beta3 distinct openings | 10 | 10 | yes |
| beta3 concentration | 0.339106 | 0.339106 | yes |
| beta3 q share | 3 of 46 (6.5%) | 3 of 46 (6.5%) | yes |
| gamma1 cards | 1 | 1 | yes |
| gamma1 commonest openings | q 23, s 6, ch 4, d 4 | q 23, s 6, ch 4, d 4 | yes |
| gamma1 distinct openings | 10 | 10 | yes |
| gamma1 concentration | 0.427970 | 0.427970 | yes |
| gamma1 q share | 23 of 46 (50.0%) | 23 of 46 (50.0%) | yes |
| gamma2 cards | 1 | 1 | yes |
| gamma2 commonest openings | o 24, d 4, a 4 | o 24, d 4, a 4 | yes |
| gamma2 distinct openings | 10 | 10 | yes |
| gamma2 concentration | 0.427956 | 0.427956 | yes |
| gamma2 q share | 2 of 46 (4.3%) | 2 of 46 (4.3%) | yes |
| distinct first glyphs, all tables | 19 | 19 | yes |
| words ending in y, T535 B seed 610 | 10,030 | 10,030 | yes |
| words ending in r, T535 B seed 610 | 3,848 | 3,848 | yes |
| words ending in n, T535 B seed 610 | 3,748 | 3,748 | yes |
| words ending in l, T535 B seed 610 | 2,720 | 2,720 | yes |

### F655 (findings.csv)

| Number | T576 | Replay | Same |
|---|---|---|---|
| verdict | refuted | refuted | yes |
| rho B, concentration | +.14 | +.14 | yes |
| rho A, concentration | +.09 | +.09 | yes |
| rho B, gamma1 and gamma2 tied | +.29 | +.29 | yes |
| rho B, q share | -.90 | -.90 | yes |
| gamma1 - gamma2 concentration | .000015 | .000014 | NO |
| same gap, unrounded, both t576.json | .0000144570 | .0000144570 | yes |
| B edge, r to gamma2 | +.255 | +.255 | yes |
| B edge, r to beta1 | +.235 | +.235 | yes |
| B edge, r to beta2 | +.230 | +.230 | yes |
| B edge, r to beta3 | +.218 | +.218 | yes |
| B edge, r to alpha | +.215 | +.215 | yes |
| B edge, r to gamma1 | +.207 | +.207 | yes |
| B edge, Voynich | +.250 | +.250 | yes |
| B edge, no y entry | +.125 | +.125 | yes |
| A edge, no y entry | +.071 | +.071 | yes |
| no y entry as share of r2, B | 53% | 53% | yes |
| median traits missed, r to gamma2 B | 1 | 1 | yes |
| r to gamma2 B seed 860 misses | wordmi, near, types | wordmi, near, types | yes |
| control: T535 B seed 610 lines, layout byte-identical | True, True | True, True | yes |
| arm texts read | 70 | 70 | yes |
| lowest reader | 99.10% | 99.10% | yes |

### Reading and controls (t576.md, controls.md, not already above)

| Number | T576 | Replay | Same |
|---|---|---|---|
| control reader | 99.30% | 99.30% | yes |
| rho A, q share | -0.75 | -0.75 | yes |
| rho A, tied | +0.23 | +0.23 | yes |
| T571 y arms rho B, A | +0.14, +0.14 | +0.14, +0.14 | yes |
| no y entry as share of r2, B, A | 53.1%, 56.6% | 53.1%, 56.6% | yes |
| three least concentrated all above gamma1 on B edge | alpha, beta1, beta3; True | alpha, beta1, beta3; True | yes |
| no y entry vs T571 y to beta1, B edge | +0.125 vs +0.124 | +0.125 vs +0.124 | yes |

Mismatches: 1: gamma1 - gamma2 concentration
