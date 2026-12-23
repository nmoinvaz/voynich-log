# T1313: recount of T527 (labels round a ring by position)

**Verdict: supported.** All 28 deciding rows of `checks.csv` match; 186 of 187 other rows match.

| Value | T527 | Recount (run1) |
|---|---:|---:|
| Rings / labels / unreadable | 32 / 363 / 8 | 32 / 363 / 8 |
| Pooled rho | +.1649 | +.164929 |
| Null sd | .0560 | .055827 |
| Length p (bar .005) | .00303 | .003140 |
| Mean glyphs by fifth | 6.39 6.42 6.80 6.94 7.00 | 6.39 6.42 6.80 6.94 7.00 |
| First-label openings (expected) | 28 of 32 (24.62) | 28 of 32 (24.62) |
| Opening p | .16666 | .166657 |
| Verdict under T527's rule | undecided | undecided |

## Failing checks

- `results/t527/results.md:100` (not deciding): f73v Lz ring of 10 shows commonest glyph `o`; it is
  a tie, `o,y`. See the first text slip.
- Blind pass only (not deciding): the C2 opening false alarm share was 0 of 400 against T527's
  .005. The tolerance fixed in the plan collapses to half a printed unit when my share is 0, so it
  was too tight. It is still recorded as a failure of that pass (`blind/values.csv`). Under the
  reviewed convention the share is .0025 and the row passes. The tolerance was not changed.

## What ran

From the worktree root, python3.14, on a Mac (the issue names another runner and Python 3.10),
one process at `nice -n 10`. `DATA` is `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1313_recount.py DATA results/t1313/blind` (commit 7da64a15) | 0 |
| `python3.14 -I -B scripts/t1313_recount.py DATA results/t1313/run1` | 0 |
| `python3.14 -I -B scripts/t1313_recount.py DATA results/t1313/run2` | 0 |
| `python3.14 -I -B scripts/t1313_checks.py results/t1313/run1` | 0 |
| `python3.14 -I -B scripts/t1313_conventions.py DATA` | 0 |

`values.csv`, `rings.csv` and `run.log` of run1 and run2 are byte-identical (`cmp`), and so are the
`checks.csv` built from either. The blind and reviewed `rings.csv` are byte-identical too.

## Order of work

The plan was pushed before any count, and the blind pass before any t527 or T517 script was read.
`results/t527/run.log` was not opened. The script in the branch head follows the reviewed
convention; the blind version is at 7da64a15. After the blind pass the checks script gained the
`where` column and `table_rows.csv`, and the draw count of the three exploratory p values was set to
T527's. The table-lookup analysis is exploratory, chosen after seeing the failing row.

## Unstated steps

See `unstated.csv`. None changes a manuscript number.

## Text slips

1. `results/t527/results.md:84,85,87,96,97,99,100`: the last three columns of the per-ring table
   come from another ring of the same page and type. `scripts/t527_ring_label_order.py:230-231`
   takes the first ring of that page and type with no more readable labels than the row's size. Only
   line 100 shows a different value. The pooled statistics do not use this lookup. See
   `table_rows.csv`.
2. `findings.csv:610` (F609): "about 6.9 later" describes the last two fifths (6.94, 7.00); the
   second and third are 6.42 and 6.80.
