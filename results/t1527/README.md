# T1527 · Recount of T670's power test

**Supported.** Under the reviewed code's conventions all 66 deciding rows and
all 688 other rows of [checks.csv](checks.csv) pass. No observed contrast was
computed. T670's call, control-failed, follows.

| Cell | Matched paragraphs | Exact null SD | Continuing hits | Paragraph-end hits |
|---|---:|---:|---:|---:|
| ZL3b filtered | 107 | .131972 | 10 | 16 |
| ZL3b all | 131 | .118817 | 15 | 16 |
| IT2a filtered | 124 | .123037 | 17 | 14 |
| IT2a all | 144 | .113477 | 14 | 16 |
| GC2a filtered | 123 | .125754 | 11 | 15 |
| GC2a all | 151 | .112448 | 14 | 17 |

Shuffles pooled: mean +.015554, variance .956257, worst cell 1.53365 SE.
The gate needs 18 of 20 in both directions in every cell, and no cell has it.
All 600 planted-interval values are identical at six decimals. The twelve
counts in the chart agree. The code runs 200 shuffles, 20 planted trials and
2,000 bootstrap draws, as assumed in the plan.

## Blind pass

The [plan](plan.md) and the [first pass](checks_blind.csv) were committed and
pushed before the reviewed code was read. The linked file now carries the 12
chart rows too; the original is at commit 05edbc18. Against the current checks the first
pass fails 26 of 66 deciding rows and 44 others. Its paragraph counts, null SDs
and matched ranges (132 to 165) differ. Its control outcome was the same: the
shuffle checks passed and the plant check failed.

The differences come from the steps in [unstated.csv](unstated.csv). The
report and plan state none of them. Each row there gives the result of putting
that one step back to the blind reading. The plant check fails in every such
variant. The verdict is judged under the code's conventions, as the rule
requires.

The reviewed reader skips the rosette pages (fRos). This removes four
paragraphs from ZL3b and GC2a, and T670's report does not say so.

## What ran

From the worktree root. Each command exited 0.

```sh
D=~/Source/voynich-log/dl/ivtff
nice -n 10 python3.14 -B -s scripts/t1527_recount.py $D results/t1527/blind.json
env PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1527_recount.py $D results/t1527/recount.json --code results/t442/t442b_tables.json
python3.14 -B -s scripts/t1527_checks.py results/t1527/blind.json results/t670/tables.md results/t1527/checks_blind.csv
python3.14 -B -s scripts/t1527_checks.py results/t1527/recount.json results/t670/tables.md results/t1527/checks.csv
```

Repeat runs with hash seeds 0 to 4 gave byte-identical recount.json. The
committed loader reproduces the logged values, so no older loader was needed.
The variants in unstated.csv add `--blind=STEP` to the second command.

T670's own scripts and their mutation checks were not run.

## Limits

The tables, graph source and chart of T670 agree. No text slip was found in
T670's files. The exact match of the planted intervals follows from using the
code's random streams; it is not an independent test of sampling error.
