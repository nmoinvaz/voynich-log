**Supported.** T406 reproduces: the replayed table and progress log are byte-identical, and every number in the F430 row follows from them. One sentence of F430 overstates the table (see below).

## Command

Run from the worktree root (plan commit 48498e43), full replay, script unchanged, seed 406, 500 draws. Exit 0, 137 s.

```sh
nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t406_fragments.py \
  ~/Source/voynich-research ~/Source/voynich-log/dl/bible SCRATCH ~/Source/voynich-log/dl \
  results/t1127/replay/t406.md > results/t1127/replay/run.log 2> results/t1127/replay/err.log
```

SCRATCH is an empty temporary folder; nothing was written to it. No sed-patched copy or worker limit was needed.
`scripts/t1127_time.py` only timed the run before the plan (exit 0). Its first tries failed on missing arguments.

## Files

| Old (results/t406) | Replay (results/t1127/replay) | Result |
|---|---|---|
| t406.md | t406.md | byte-identical |
| err.log | err.log | byte-identical |
| run.log | run.log | differs only by the old file's last line, `exit 0`, which the script does not print |

The identical table covers all 16 rows (pairs, joined, null, excess, z, N symbols), the control result and the script's verdict.

## F430 numbers

| Number | Logged | Replayed | Match |
|---|---|---|---|
| N pairs ZL / IT | 1,816 / 1,604 | 1816 / 1604 | yes |
| N joined vs null, ZL | .212 vs .157 | .2120 vs .1569 | yes |
| N joined vs null, IT | .113 vs .091 | .1128 vs .0907 | yes |
| N excess, z, ZL | +.055, 10.2 | +.0551, 10.2 | yes |
| N excess, z, IT | +.022, 4.4 | +.0222, 4.4 | yes |
| C excess, z, ZL | +.027, 35.8 | +.0274, 35.8 | yes |
| C excess, z, IT | +.021, 28.9 | +.0209, 28.9 | yes |
| Latin C excess | +.000 | +.0000 | yes |
| Cut Latin N excess, z | +.040, 79.7 | +.0395, 79.7 | yes (.0395 rounds to .040) |
| Cut Latin N / C excess | 6.7x | .0395 / .0059 = 6.7 | yes |
| Plain Latin z_N | -5.7 | -5.7 | yes |
| N / C excess, ZL | 2x | 2.01 | yes |
| N / C excess, IT | 1x | 1.06 | yes |
| Verdict | undecided | undecided | yes |

## Disagreement with the text

F430 (`findings.csv:431`) says "Two spaced Voynich words make a third Voynich word at twice chance whatever the first ends in".
The table (`results/t406/t406.md`, same in the replay) gives joined / null:

| Text | Closer-final (C) | Non-closing (N) |
|---|---|---|
| ZL A+B | 2.14 | 1.35 |
| IT A+B | 2.13 | 1.24 |

"Twice chance" holds for class C only. N has the larger or equal excess in points but the smaller ratio.
The verdict is unaffected: the rule is on excess and z.
