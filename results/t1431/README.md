# T1431: independent recount of T106's Voynich line traits

**Verdict: supported.** Under the loader as it ran when T106 was logged (letters inside `{...}` deleted),
every deciding value reproduces: lines, across-line pairs, last-symbol information and the coupling kept
across lines, in A and in B. T106's own Voynich-side call follows (last-symbol info >= 2.1% and retention
<= 50% in both). No recount of T106 was in the ledger before this one.

Dante, the Latin hymns and the 8-word cuts are out of scope and taken as printed.

## Result

Own values from `results/t1431/run1/counts.csv`, ZL3b, logged-era reading. Target: `results/t106.md:3-4`.

| Measure | A target | A own | B target | B own | Deciding |
|---|---:|---:|---:|---:|---|
| Lines | 1,557 | 1,557 | 2,467 | 2,467 | yes |
| Across-line pairs | 1,443 | 1,443 | 2,385 | 2,385 | yes |
| Words per line | 7.2 | 7.2 | 9.3 | 9.3 | no |
| First-symbol info | 2.5% | 2.5% | 3.9% | 3.9% | no |
| Last-symbol info | 2.1% | 2.1% (2.129%) | 2.6% | 2.6% (2.566%) | yes |
| Coupling kept, one draw at the code's seed 1 | -9% | -9% (-8.56%) | 6% | 6% (6.41%) | no (exact check) |
| Coupling kept, 1,000 fresh draws, mean (per-draw SD) | -9% | -8.0% (1.1) | 6% | 6.5% (0.4) | yes |

Within-line pair counts also match T056's printed 9,675 and 20,572.

Coupling tolerance (fixed in `plan.md`): |own - target| <= 4 * sqrt(SE_target^2 + SE_own^2) + 0.005.
The reviewed code ran one draw (seed 1, five own-start shuffles), so SE_target is the per-draw SD.

| Lang | Difference | Tolerance | Result |
|---|---:|---:|---|
| A | .0105 | .0496 | within |
| B | .0047 | .0222 | within |

Last-symbol info is exact: the A bar of 2.1% is met with 2.129% unrounded, so the call does not hang on rounding.
The A coupling is fragile at the printed digit: fresh draws center on -8.0%, and only the seed-1 draw prints -9%.
It is inside the tolerance and far under the 50% bar.

## Current loader, beside (not deciding)

Letters inside `{...}` kept, as the committed loader reads. This is the same shift T796 logged for F050.

| Measure | A | B | Differs from T106's print |
|---|---:|---:|---|
| Lines | 1,557 | 2,466 | B by 1 (`counts.csv:5`) |
| Across pairs | 1,443 | 2,384 | B by 1 (`counts.csv:5`) |
| Last-symbol info | 2.1% | 2.6% | no |
| Coupling kept, seed 1 | -6% | 7% | both (`counts.csv:4`, `:5`) |
| Coupling kept, 1,000 draws | -7.0% | 7.6% | within tolerance |

The calls are the same under both readings.

## Unstated steps (plan defects, not failing checks)

Pass 1 used my own choices, written in `plan.md` before any count. The reviewed code was read afterwards
(`scripts/t106_verse.py`, `t101_104.py` `edge_info`, `mx.py`, `vx.py`). Pass 1 matched lines but not across
pairs, words per line or the info shares (`pass1/lines.csv`, `pass1/grid.txt`). Pass 2 (`run1`) uses the code's steps.
The table moves one step at a time from the code's convention (logged-era reading, `run1/unstated_sensitivity.csv`).

| Step | Stated where | Reviewed code's convention (used) | Effect of the other choice (A / B) |
|---|---|---|---|
| Across pairs | T056 row says "same paragraph" | Last word of a line to the first of the next, within one page | By paragraph: 1,415 / 2,356 pairs, not 1,443 / 2,385; kept -8% / 8% |
| Lines used for info | not stated; T104's table shows 1,514 / 2,439 | Only lines of 3 or more words (needs first, middle, last); T106's Lines column counts all lines of 1 or more | n/a; lines of 3 or more give 1,514 / 2,439 as T104 printed |
| Words kept | not stated | Only words of plain a-z letters; words with `?`, `'` or `@` codes dropped | Kept: 7.3 / 9.4 words per line (not 7.2 / 9.3), last info 2.2% in A, kept -6% / 8% |
| Drawing gaps `<->` | not stated | Word split | Joined: 6.9 words per line in A, first info 2.8%, last 2.3%, kept -7% |
| Comma | not stated | Word split | Joined: 6.7 / 8.7 words per line, kept -12% in A, last info 2.8% in B |
| Other tags (`<%>`, `<$>`, `<!..>`, `<~>`) | not stated | Removed without a split | not varied |
| `[a:b]` | not stated | First reading | not varied |
| Braces `{...}` | F050 note only | Logged-era: letters deleted (decides); current: kept (beside) | table above |
| Glyph units | not stated | cth ckh cph cfh ch sh, else one letter | not varied |
| Position classes | T104 row | first, middle, last word of the line | not varied |
| Coupling shuffle | T056 note | Next-word first glyphs permuted among the sample's pairs, mean of 5 shuffles (`Random(s)`, s 0-4); sample `Random(1).sample` | not varied |
| Draw count | not stated | One draw | tolerance uses the per-draw SD |

The Lines column and the info columns of T106's table cover different line sets (all lines against lines of 3 or more words).
Neither the report nor the task row says so.

## Checks

* `checks.csv`: every row with target, own value, deciding flag, result and the location of each failing case.
  The only differing rows are the non-deciding current-loader ones (`counts.csv:4-5` against `results/t106.md:3-4`).
* Two runs are byte-identical: `diff -r run1 run2` is empty (`run2` is the second run).
* Control: with no control task in scope, the check is the printed T106 numbers themselves; within pairs also agree with T056.
* Python 3.13, standard library, one process under `nice -n 10`, about 40 s per run.

## Files

| File | Content |
|---|---|
| `plan.md`, `plan.sha256` | rule, tolerances and pre-count choices, written before any count |
| `run1/`, `run2/` | `counts.csv`, `checks_raw.csv`, `unstated_sensitivity.csv` |
| `pass1/` | counts under my pre-code choices (`lines.csv`, `grid.txt`), kept as the failed first reading |
| `checks.csv` | final check table |
| `../../scripts/t1431_recount.py`, `t1431_grid1.py` | pass 1 |
| `../../scripts/t1431_final.py`, `t1431_sens.py`, `t1431_checks.py` | pass 2, sensitivity, check table |

`t1431_grid1.py` (pass 1 grid) was exploratory. Run it as `python3 -I -B scripts/t1431_final.py dl/ivtff/ZL3b-n.txt results/t1431/run1 1000`.
