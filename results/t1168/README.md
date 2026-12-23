# T1168 · Does T662 reproduce on a replay of its own scripts?

Verdict: **supported**. 398 of 398 compared values match; 10 of 10 output files are byte-identical.

F743 stands: the power gate fails in ZL3b in both classes, so no observed count is computed.

No script, seed or argument was changed. No path fix or worker limit was needed. Drift is not used and the solver is not called.

## Commands

From the worktree root, with `W=$PWD`, `R=~/Source/voynich-research`, `D=~/Source/voynich-log/dl`.

| Command | Exit |
|---|---|
| `sh scripts/t662_run.sh $R $D $W/results/t1168/replay gate score report` (6 s) | 0 |
| `python3.14 -I -B scripts/t662_graph.py $W/results/t1168/replay` | 0 |
| `python -P -B scripts/t662_turn.py . $D/bible $W/scripts $D <scratch> gate ZL3b --mutate=foldout` (from `$R`, must fail) | 1, as expected |
| `python3.14 -I -B scripts/t1168_compare.py $R $D` | 0 |

The third command runs under the same `uv run ... --with numpy` prefix as `t662_run.sh`. Its output is `mutate.log`.

## Files

| File | T662 bytes | Replay bytes | Identical |
|---|---|---|---|
| gate-a.log | 118 | 118 | yes |
| gate-b.log | 58 | 58 | yes |
| gate_GC2a.json | 1043 | 1043 | yes |
| gate_IT2a.json | 1034 | 1034 | yes |
| gate_ZL3b.json | 1050 | 1050 | yes |
| report.log | 1835 | 1835 | yes |
| score-a.log | 64 | 64 | yes |
| score-b.log | 32 | 32 | yes |
| t662.md | 1835 | 1835 | yes |
| t662.svg | 15234 | 15234 | yes |

## Compared values by source

| Source | Values | Matching |
|---|---|---|
| file | 10 | 10 |
| gate_ZL3b.json | 54 | 54 |
| gate_IT2a.json | 54 | 54 |
| gate_GC2a.json | 54 | 54 |
| t662.md table 1 | 48 | 48 |
| t662.md table 2 | 18 | 18 |
| t662.md table 3 | 66 | 66 |
| plan.md pairs | 15 | 15 |
| plan.md gate | 42 | 42 |
| plan.md prose | 5 | 5 |
| F743 | 11 | 11 |
| T658 constants | 21 | 21 |

Every single value, with both sides, is in `compare.csv`.

## F743

| Item | F743 | Replay | Match |
|---|---|---|---|
| verdict word | control-failed | control-failed | yes |
| ZL facing detections | 15/20 across facing pages | 15/20 across facing pages | yes |
| ZL turned detections | 14/20 across turned ones | 14/20 across turned ones | yes |
| gate bar | bar 16 | bar 16 | yes |
| ZL lower lines that can complete a pair | only 9 of the 81 facing and 86 turned pairs | only 9 of the 81 facing and 86 turned pairs | yes |
| IT2a facing | IT2a facing 16/20 | IT2a facing 16/20 | yes |
| IT2a turned | turned 0/20 completed | turned 0/20 completed | yes |
| GC2a facing | GC2a facing 17/20 | GC2a facing 17/20 | yes |
| GC2a turned | turned 7/20 | turned 7/20 | yes |
| eligible pairs, range over readings and classes | 4-9 eligible pairs | 4-9 eligible pairs | yes |
| observed count | no observed count computed | no observed count computed | yes |

## Gate and counts per class

T662's value and the replay's are the same in every cell below.

| Reading | Class | Pairs | First/only | Null-mean | Planted | Completed | Detected | False | Gate |
|---|---|---|---|---|---|---|---|---|---|
| ZL3b | facing | 81 | 81/0 | 2.74 | 4 | 20 | 15 | 0 | untestable |
| ZL3b | turned | 86 | 86/0 | 2.10 | 4 | 20 | 14 | 0 | untestable |
| IT2a | facing | 81 | 81/0 | 1.19 | 4 | 16 | 16 | 0 | testable |
| IT2a | turned | 86 | 86/0 | 1.23 | 5 | 0 | 0 | 0 | untestable |
| GC2a | facing | 81 | 81/0 | 1.68 | 4 | 17 | 17 | 0 | testable |
| GC2a | turned | 86 | 86/0 | 1.38 | 4 | 9 | 7 | 0 | untestable |

| Reading | Class | Pairs | Lower-opens-o/d/q/ch/sh | Upper-opens-y/o/d/s/q |
|---|---|---|---|---|
| ZL3b | facing | 81 | 9 | 62 |
| ZL3b | turned | 86 | 9 | 75 |
| IT2a | facing | 81 | 5 | 62 |
| IT2a | turned | 86 | 4 | 73 |
| GC2a | facing | 81 | 6 | 61 |
| GC2a | turned | 86 | 5 | 75 |

| Reading | Class | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ZL3b | facing | 2 | 6 | 10 | 15 | 15 | 9 | 3 | 0 | 0 | 0 | 0 |
| ZL3b | turned | 0 | 11 | 13 | 15 | 19 | 12 | 6 | 1 | 0 | 0 | 0 |
| IT2a | facing | 4 | 13 | 13 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| IT2a | turned | 2 | 7 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| GC2a | facing | 2 | 10 | 13 | 11 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| GC2a | turned | 1 | 5 | 6 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## T662 plan.md

### plan.md pairs

| Item | T662 | Replay | Match |
|---|---|---|---|
| ZL3b facing pairs | 81 | 81 | yes |
| ZL3b turned pairs | 86 | 86 | yes |
| ZL3b facing first-role pairs | first 81 | first 81 | yes |
| ZL3b turned first-role pairs | first 86 | first 86 | yes |
| ZL3b within-paragraph line pairs | 3378 | 3378 | yes |
| IT2a facing pairs | 81 | 81 | yes |
| IT2a turned pairs | 86 | 86 | yes |
| IT2a facing first-role pairs | first 81 | first 81 | yes |
| IT2a turned first-role pairs | first 86 | first 86 | yes |
| IT2a within-paragraph line pairs | 3343 | 3343 | yes |
| GC2a facing pairs | 81 | 81 | yes |
| GC2a turned pairs | 86 | 86 | yes |
| GC2a facing first-role pairs | first 81 | first 81 | yes |
| GC2a turned first-role pairs | first 86 | first 86 | yes |
| GC2a within-paragraph line pairs | 3336 | 3336 | yes |

### plan.md gate

| Item | T662 | Replay | Match |
|---|---|---|---|
| ZL3b facing Null mean | 2.74 | 2.74 | yes |
| ZL3b facing Hits needed for p < .01 | 7 | 7 | yes |
| ZL3b facing Planted | 4 | 4 | yes |
| ZL3b facing Plants completed | 20 | 20 | yes |
| ZL3b facing Detected of 20 | 15 | 15 | yes |
| ZL3b facing False of 20 | 0 | 0 | yes |
| ZL3b facing Gate | untestable | untestable | yes |
| ZL3b turned Null mean | 2.10 | 2.10 | yes |
| ZL3b turned Hits needed for p < .01 | 6 | 6 | yes |
| ZL3b turned Planted | 4 | 4 | yes |
| ZL3b turned Plants completed | 20 | 20 | yes |
| ZL3b turned Detected of 20 | 14 | 14 | yes |
| ZL3b turned False of 20 | 0 | 0 | yes |
| ZL3b turned Gate | untestable | untestable | yes |
| IT2a facing Null mean | 1.19 | 1.19 | yes |
| IT2a facing Hits needed for p < .01 | 4 | 4 | yes |
| IT2a facing Planted | 4 | 4 | yes |
| IT2a facing Plants completed | 16 | 16 | yes |
| IT2a facing Detected of 20 | 16 | 16 | yes |
| IT2a facing False of 20 | 0 | 0 | yes |
| IT2a facing Gate | testable | testable | yes |
| IT2a turned Null mean | 1.23 | 1.23 | yes |
| IT2a turned Hits needed for p < .01 | 4 | 4 | yes |
| IT2a turned Planted | 5 | 5 | yes |
| IT2a turned Plants completed | 0 | 0 | yes |
| IT2a turned Detected of 20 | 0 | 0 | yes |
| IT2a turned False of 20 | 0 | 0 | yes |
| IT2a turned Gate | untestable | untestable | yes |
| GC2a facing Null mean | 1.68 | 1.68 | yes |
| GC2a facing Hits needed for p < .01 | 5 | 5 | yes |
| GC2a facing Planted | 4 | 4 | yes |
| GC2a facing Plants completed | 17 | 17 | yes |
| GC2a facing Detected of 20 | 17 | 17 | yes |
| GC2a facing False of 20 | 0 | 0 | yes |
| GC2a facing Gate | testable | testable | yes |
| GC2a turned Null mean | 1.38 | 1.38 | yes |
| GC2a turned Hits needed for p < .01 | 5 | 5 | yes |
| GC2a turned Planted | 4 | 4 | yes |
| GC2a turned Plants completed | 9 | 9 | yes |
| GC2a turned Detected of 20 | 7 | 7 | yes |
| GC2a turned False of 20 | 0 | 0 | yes |
| GC2a turned Gate | untestable | untestable | yes |

### plan.md prose

| Item | T662 | Replay | Match |
|---|---|---|---|
| planted hits facing/turned (ZL3b, IT2a, GC2a) | 4/4, 4/5, 4/4 | 4/4, 4/5, 4/4 | yes |
| ZL3b facing pairs across a folio gap | 3 | 3 | yes |
| IT2a facing pairs across a folio gap | 3 | 3 | yes |
| GC2a facing pairs across a folio gap | 3 | 3 | yes |
| --mutate=foldout fails the fixture | page pair fixture differs | page pair fixture differs | yes |

## T658 constants against results/t658/tables.md

| Reading and pair | In t662_turn.py | In T658's table | Match |
|---|---|---|---|
| ZL3b y>o count, expected | (94, 73.88438) | (94, 73.88438) | yes |
| ZL3b y>d count, expected | (114, 89.069491) | (114, 89.069491) | yes |
| ZL3b o>q count, expected | (130, 93.410137) | (130, 93.410137) | yes |
| ZL3b d>q count, expected | (119, 87.425266) | (119, 87.425266) | yes |
| ZL3b s>q count, expected | (75, 59.508787) | (75, 59.508787) | yes |
| ZL3b q>ch count, expected | (63, 37.105852) | (63, 37.105852) | yes |
| ZL3b q>sh count, expected | (52, 31.810093) | (52, 31.810093) | yes |
| GC2a y>o count, expected | (93, 71.09182) | (93, 71.09182) | yes |
| GC2a y>d count, expected | (107, 85.754447) | (107, 85.754447) | yes |
| GC2a o>q count, expected | (128, 92.977954) | (128, 92.977954) | yes |
| GC2a d>q count, expected | (115, 87.545757) | (115, 87.545757) | yes |
| GC2a s>q count, expected | (74, 57.015189) | (74, 57.015189) | yes |
| GC2a q>ch count, expected | (62, 38.667158) | (62, 38.667158) | yes |
| GC2a q>sh count, expected | (50, 32.418393) | (50, 32.418393) | yes |
| IT2a y>o count, expected | (90, 69.523118) | (90, 69.523118) | yes |
| IT2a y>d count, expected | (110, 85.50318) | (110, 85.50318) | yes |
| IT2a o>q count, expected | (134, 95.748665) | (134, 95.748665) | yes |
| IT2a d>q count, expected | (123, 90.302147) | (123, 90.302147) | yes |
| IT2a s>q count, expected | (76, 59.025379) | (76, 59.025379) | yes |
| IT2a q>ch count, expected | (62, 35.75261) | (62, 35.75261) | yes |
| IT2a q>sh count, expected | (53, 32.81296) | (53, 32.81296) | yes |

## Notes

These do not change the verdict.

- F743 says a page's first paragraph line opens with a gallows. The share of lower lines opening with t, k, p, f or a benched gallows is below. T662 does not log these counts.

| Reading | Class | Gallows | Pairs | Share |
|---|---|---|---|---|
| ZL3b | facing | 70 | 81 | 86.4% |
| ZL3b | turned | 74 | 86 | 86.0% |
| IT2a | facing | 76 | 81 | 93.8% |
| IT2a | turned | 81 | 86 | 94.2% |
| GC2a | facing | 75 | 81 | 92.6% |
| GC2a | turned | 80 | 86 | 93.0% |

- The footnote in `t662.svg` says plants past 5 hits stall. In ZL3b most still complete at 6: detections are 15 of 20 facing and 19 of 20 turned, and fall from 7.

## Graph

![planted detections by class](replay/t662.svg)

## Inputs

`inputs.sha256` lists the 88 files read on load. Of the 83 tracked in the ledger, 0 differ from T662's commit 94739aa6.
voynich-research is at 816e49d (2026-12-16), older than T662. `texts.sha256` hashes the replayed files; none is over 100 kB.
