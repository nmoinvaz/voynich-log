# T1458: recount of T418b (issue #1061)

## Verdict: refuted, on two rounded numbers in F449

The report, the control outcomes and the call all reproduce. Two 3-decimal D values in F449 do not
match under the exact rule fixed in plan.md. Both look like the report's 4-decimal value rounded a
second time.

| F449 row | F449 | Recount (exact) | To 3 decimals | Report prints |
|---|---:|---:|---:|---:|
| IT2a B herbal D (findings.csv:450) | +.018 | +.017465 | +.017 | +.0175 |
| ZL B biological D (findings.csv:450) | +.015 | +.014458 | +.014 | +.0145 |

F449 gives one number for B biological. IT2a's +.015373 does round to it.

Suggested ledger text: "B herbal +.015 / +.017, B biological +.014 / +.015". Issue #1061's
hypothesis repeats both numbers. Nothing in T418b's computation is wrong.

## What reproduces

Judged under the code's reading (checks.csv, 172 rows, 3 failing):

- Every page count, head and later share, D and Q in the report, exact.
- Every excess p, heterogeneity p, tested CI end, control count, q and added D, within tolerance.
- All seven control bars pass. Heterogeneity: same in A and B. Recipes: not shown.

The third failing row does not decide. It is the upper CI end of IT2a B T (5 pages, untested):
.0948 in the report, .0900 here. The exact bootstrap over all 3125 resamples puts the 97.5% point at
.0900. .0948 covers quantiles .977 to .980, within draw noise of .975 at 2000 draws (effects.csv).

The count tolerances are wide at 20 pours. The herbal-only row (10 in the report, 12 here) would
accept almost any count, so the bar outcomes say more than the tolerance does.

## Loader

The logged values come from t328_gap_junction.lines, unchanged since the task was logged. No older
loader was needed. It drops any word holding `?`, `@NNN;` or an apostrophe. Stripping those
characters instead moves D by up to .0016 (unstated.csv).

## Own first reading

own.csv was committed before T418's code was opened. It counted p and f over letters. It gave the
same control outcomes and calls, with lower A herbal D: +.0208 ZL and +.0209 IT2a, herbal-only
plant 10 of 20. unstated.csv lists every step where the two readings differ.

## Independence

Before own.csv was pushed, only results/t418b/t418b.md, T418's task row, F449 and the issue were
read. The IVTFF files were inspected for markup.

In earlier tasks this runner read t201_205.py, t156_161.py, t162_169.py, t184_192.py, t177_183.py,
t193_200.py, t062_burst.py, t252_joins.py, t342_near_repeats.py, t057_edge_cells.py,
t045_separators.py, vx.py, the T142/T146 scripts and the T125/T126 code in T1442. None is T418b's
script. vx.py calls the glyph pattern T418b uses; the first reading did not use it.

## Deviations

- Run on macOS with Python 3.14, not on surface-laptop-4 with Python 3.10 as the issue says.
- The Latin Bible is too short for 20 consecutive pours, so the first reading's pours wrap to the
  start. plan.md did not say so.
- The plan's "added D" over tested B pages became all B pages in the second reading, as the code does.

## Text notes in T418's files

- findings.csv:450: the two double-rounded values above.
- results/t418b/t418b.md:3: "as T413d" leaves out that the page's first paragraph must have 2+ lines,
  and "p/f share" does not say that the unit is the glyph. No number is affected by the omission
  itself.

## Commands

From the worktree root, `python3.14 -I -B` at `nice -n 10`, one process. All exited 0.

```
scripts/t1458_recount.py ~/Source/voynich-log/dl results/t1458/own.csv
scripts/t1458_reviewed.py ~/Source/voynich-log/dl results/t418b/t418b.md results/t1458/reviewed.csv results/t1458/checks.csv
scripts/t1458_effects.py ~/Source/voynich-log/dl results/t1458/effects.csv
```

Each was run twice. `cmp` exits 0 for own.csv (also against the committed first run), reviewed.csv,
checks.csv and effects.csv.

| Input | SHA-256 |
|---|---|
| ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |
