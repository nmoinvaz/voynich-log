# T1581 · Recount of T929

**Supported.** The recount reproduces every census value in T929's report and F1018.
[checks.csv](checks.csv) has 61 rows, all deciding and all matching exactly. There is no
failing case.

With each witness's own interior vocabulary, 3,105 of 84,873 physical later lines move
(3.66%). The witnesses above 5% are H2, H3, H4, H5, H9 and H11.

The blind pass (commit ed3669ef) already matched. Its 3,320 changed lines are the same as
T929's, row for row ([compare.log](compare.log)).

## Gate

The pooled pass meets all 216 entries of T652's candidate table, the 84,556 later-line total
and the 364 manifest hashes ([gate.csv](gate.csv)).

The plan's defaults for the open choices held. Details of the parse were fitted to the T652
table before any own-vocabulary count: the second pilcrow character, the Berlin links, and
which first lines enter the table's marked column.

## Unstated steps

[unstated.csv](unstated.csv) lists them with their effect. [variants.csv](variants.csv) is
exploratory: it recounts under six other readings. None meets the gate. All six keep the
call, since at least five witnesses stay above 5%.

The reviewed code differs from the recount in two parsing details, the split-mark characters
and the Berlin links. Neither changes a count.

## Text slips

None found in T929's report or plan, or in F1018.

## What ran

From the worktree root, Python 3.14, one process at nice 10. All exited 0.

| Command | Result |
|---|---|
| `sh scripts/t1581_run.sh ~/Source/voynich-log/dl <scratch>` | two runs, byte-identical |
| `python3.14 -I -B scripts/t1581_variants.py . ~/Source/voynich-log/dl results/t1581/variants.csv` | 7 readings |
| `python3.14 -I -B scripts/t1581_checks.py` | 61 rows, 0 failing |
| `python3.14 -B -s scripts/t1581_compare.py ~/Source/voynich-log/dl` | 0 differing lines |

Nothing here depends on set order. T929's synthetic fixtures, join mutation and byte replay
were not rerun; they are not census values.
