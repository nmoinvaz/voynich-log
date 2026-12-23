# T1687: does an independent recount reproduce T1679's run-length page lean?

**Verdict: supported.** All 145 rows of [checks.csv](checks.csv) match, exactly or within tolerance,
21 of them deciding. Both
`IT2a` gates pass and the call is the same.

| Deciding value | T1679 | Recount |
|---|---:|---:|
| `IT2a` cells, pages | 177, 109 | 177, 109 |
| `IT2a` mean z², all | 4.560 | 4.560 |
| `IT2a` null 99th percentile | 1.258 | 1.264 |
| `IT2a` p | .0001 | .0001 |
| Forecast above the 99th percentile | 1000 of 1000 | 1000 of 1000 |
| Control above the 99th percentile | 20 of 20 | 20 of 20 |
| Null arm above the 99th percentile | 0 of 20 | 0 of 20 |
| `GC2a` mean z², all | 4.46 | 4.46 |
| `IT2a` mean z²: `e`, `i`, A, B | 3.68, 5.49, 1.51, 5.37 | 3.68, 5.49, 1.51, 5.37 |

The loader matches every line, token and twin count in T1639's `pairs.md`. In both files, each cell's
page, class, token count, `V` and z equal T1679's committed values, with a z difference of 0.

The one count of copies that differs is the `GC2a` null arm: 1 of 20 here, 0 of 20 in T1679. It is
not deciding and sits within tolerance.

## Slip in T1679's files

1. `results/t1679/plan.md:130` says each of cells, forecast, control and score is committed before the
   next runs. Cells and forecast share one commit, `b1f7d608` (`results/t1679/README.md:120-121`). `plan.md:59`
   still holds: the cells were committed before the score, the first step that computes `O - E`. No
   value is affected.

No wrong number was found.

## Unstated steps

[unstated.csv](unstated.csv) lists them. Only the median convention touches a compared value, in the
fourth digit or later. The rest change the random draws or nothing.

## Not checked

T1679's exit codes, its 40-run repeat over hash seeds and the two runs of its graph. T1679's scripts
were not run.

## Exposure

* Read before the blind counts were pushed (`3b826bae`): T1679's README and plan, T1639's `pairs.md`
  and plan, T1663's plan, the T1679, T1663 and T1639 rows, issue #1290, and the auto-memory index
  lines shown at the start of the session.
* The code builds on my own blind T1663 recount, `scripts/t1672.py` (all read) and the first 80 lines
  of `scripts/t1672_checks.py`, on `runs/i1275-t1672`.
* No memory file on T1679, T1663, T1639 or T1653 was opened. The session was cleared before the task,
  and I recall no T1679 code.
* Read after: `t1679.py`, `t1663.py`, `t1679_overlap.py`, `t1679_graph.py`, T1679's JSON files and
  `results/t1607/pairs.json`.

## Checker fix

The first run of `t1687_checks.py` failed one of its own rows: it looked for `cheedy` and `sheedy` in
the `e` list, where the twin is `cheedy` and `chedy`. The row was fixed and both runs repeated before
`checks.csv` was committed. The counts and `t1687.py` did not change.

## Commands

From the repository root, Python 3.14.10, standard library. `<dl>` is `~/Source/voynich-log/dl` and
`<scratch>` an empty folder.

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1687.py <dl> <scratch> --quick` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1687.py <dl> results/t1687` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1687.py <dl> <scratch>` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1687_checks.py <dl> results/t1687 results/t1687` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1687_checks.py <dl> <scratch> <scratch>` | 0 |

The second runs gave the same bytes as the first (`cmp`) for both count files and `checks.csv`. `-I`
ignores `PYTHONHASHSEED`, so each run took a random hash seed. A full count run took about 2 minutes.
