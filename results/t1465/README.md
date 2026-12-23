# T1465: independent recount of T418d and T418d2 (squeezed spaces near the right margin)

**Verdict: supported.** Every deciding value reproduces and the control-failed calls follow. Rows depending on draws match within the stated tolerance. With the reviewed scripts' seeds, my own code reproduces every logged control row, count and interval digit for digit.

Question: did the scribe squeeze words together nearing the margin, read from where the transcriber marked a doubtful space? Neither report can say: T418d's shuffled control fires 3 of 10, T418d2's squeeze plant is found 7 of 10 against a bar of 8, and IT2a has no marks. ZL's excess before the last word (OR 2.24) stays exploratory.

## What was run

| Pass | Script | Conventions | Used for |
|---|---|---|---|
| 1, frozen first | `scripts/t1465_recount.py` | the choices in plan.md, written before any count (log `first/run.log`, sha256 in `first/FROZEN.sha256`) | what the reports alone give |
| 2 | `scripts/t1465_code.py` | conventions read from the reviewed scripts after pass 1 was frozen; own code, own seeds (Random 1465-series) | deciding and exploratory rows, extras |
| 3 | `scripts/t1465_stream.py` | pass 2's code with the reviewed seeds and call order | draw-for-draw check of the logged control rows |
| checks | `scripts/t1465_checks.py` | compares the logs with the logged values | `checks.csv` |

Support files: `scripts/t1465_parse.py` holds the parsers; `explore*.py` were the variant search for pass 1 (they looked at gap totals only). No reviewed script was run or imported. Python standard library only. Run order and commands: `cd <scratch> && nice -n 10 python3 -I -B -u scripts/t1465_code.py <ivtff dir> <out dir> keep` (and `delete`), `t1465_stream.py <ivtff> <out>`, `t1465_checks.py <out>`.

plan.md is dated before any count; no commit was possible (no credentials), so the order is evidenced by plan.md's sha256 (`ad1a9dd4...`, 11:27 UTC) and `first/FROZEN.sha256` (11:31 UTC, before the reviewed code was opened).

## Results (deciding)

| Item | Logged | Recount | Result |
|---|---|---|---|
| ZL commas after the locus | 2,749 | 2,749 | match |
| IT2a commas after the locus | 0 | 0 | match |
| ZL gaps A+B / A / B | 19,465 / 4,834 / 14,631 | 19,465 / 4,834 / 14,631 | match |
| IT2a gaps A+B / A / B | 18,836 / 4,389 / 14,447 | 18,836 / 4,389 / 14,447 | match |
| Short paragraph-final gaps ZL / IT2a | 825 / 755 | 825 / 755 | match |
| T418d negative control "supported" of 10 | 3 | 3 (reviewed seeds); 4 (own seeds) | match (own seeds inside the pooled-p tolerance) |
| T418d negative OR k1 over ten runs | 1.38 to 1.57, CIs above 1 | 1.38 to 1.57, CIs above 1 (reviewed seeds); own seeds 1.44 and 1.56 for runs 1 and 2 | match |
| T418d2 negative / squeeze plant / position-only plant, ZL | 0 / 7 / 0 | 0 / 7 / 0 (reviewed seeds); 0 / 6 / 0 (own seeds) | match |
| IT2a negative / squeeze / position-only, "supported" of 10 | 10 / 10 / 10 | 10 / 10 / 10 | match |
| Call, T418d and T418d2 | control-failed | control-failed | follows |

## Results (exploratory; checked, not deciding)

| Row (ZL, A+B unless noted) | Logged | Reviewed seeds | Own seeds |
|---|---|---|---|
| Uncertain rate mid / k2 / k1 | .070 / .076 / .130 | same | same |
| OR k1 (95%) | 2.24 (1.68 to 3.01) | 2.24 (1.68 to 3.01) | 2.24 (1.67 to 2.95) |
| OR k2 (95%) | 1.03 (.78 to 1.32) | 1.03 (.78 to 1.32) | 1.03 (.77 to 1.32) |
| OR k1 fuller / less full; ratio | 2.44 / 1.87; 1.30 (.56 to 2.91) | same | 2.44 / 1.87; 1.30 (.55 to 3.05) |
| A: OR k1; B: OR k1 | 2.66 (1.40 to 5.82); 2.16 (1.58 to 3.02) | same | 2.66 (1.39 to 5.31); 2.16 (1.56 to 3.04) |
| Short paragraph-final lines, rate mid / k1 | .098 / .088 | | .098 / .088 |
| T418d2 control rows runs 1 and 2 (rates, ORs, intervals, hi/lo) | six rows in the report | all six identical | not applicable |

Own-seed interval ends sit inside 4 sqrt(2) SE_own + .005 of the logged ends, with SE_own from five reruns at 1000 draws (`checks.csv`). Everything else in the two tables is exact. No check fails (`checks.csv`).

## Unstated steps (plan defects, not failing checks)

The two reports do not state these; pass 1 guessed, the reviewed code decides. Pass 1 gave 22,500 ZL gaps (A 6,709, B 15,791), OR k1 2.52 (1.80 to 3.40), not the logged values.

| Step | Pass 1 guess | Reviewed code's convention | Effect |
|---|---|---|---|
| Lines with a drawing gap `<->` | drop the gap only | drop the whole line | gap totals |
| Minimum words | 5 | none: gaps from the second word on, so 3-word lines give one gap | gap totals |
| Words with `?`, `@NNN;`, `'` or other non-letters | kept as glyphs | unreadable: gaps next to them dropped, word still counts for position | gap totals |
| `{..}` | letters deleted (older loader) | letters kept (committed loader) | with deletion ZL gives 19,552 gaps (A 4,867, B 14,685), OR k1 2.29 (1.70 to 3.01): the logged values need the committed loader, no older loader |
| `[a:b]` | first alternative | first alternative | none |
| Right word length strata | exact length capped at 8 | 1-2, 3-4, 5+ glyph units | ORs |
| Glyph units | cth ckh cph cfh ch sh | the same (letters only, `[a-z]`) | none |
| Fill | glyph count over the median of scored lines | EVA letters plus spaces over the median of the page's non-final lines (drawing-gap lines included); hi if >= 1 | hi / lo |
| Paragraph-final line | ends in `<$>` | ends in `<$>`, or the next line starts a paragraph, or the page ends | final-line counts |
| Short paragraph-final lines | all final lines | final, not paragraph-first, fill <= .6 | 825 / 755 |
| First gap | left out | left out (after the first word) | none |
| Squeeze and position-only plants | size chosen to match the logged OR | +50% of the k1 base rate, in hi-fill lines or all lines | control counts |
| Reading rule | supported: both intervals above 1 | same, plus refuted if the k1 upper end is below 1.2 | none for supported counts |
| Interval ends | percentile | sorted draw at int(.025 n) and int(.975 n) - 1 | last digit |
| Zero-mark strata (IT2a) | nan | OR inf when no unexposed uncertain mark exists | IT2a rows |
| Control seeds | Random(1465) series | seeds 4184 and 41842, runs offset by 100 k plus the kind's name length | exact rows |
| Bootstrap draws | 500 controls, 1000 Voynich | the same | none |

## Extra runs (labelled extra; not part of the logged design)

Their plant, my seeds, 100 runs each, 200 page draws:

| Control | Rate "supported" per run | Chance of passing the bar in 10 runs |
|---|---:|---|
| T418d2 negative | 0.00 | passes (at most 1) |
| T418d2 squeeze plant | 0.62 | 8+ of 10 about 20% |
| T418d2 position-only plant | 0.00 | passes (at most 2) |
| T418d negative, pages pooled (150 draws, 30 runs) | 6/30 = .20 | at most 1 of 10 about 38% |

The squeeze plant is too weak for its bar: the control-failed call for T418d2 holds in about four sets of ten runs in five. T418d's 3 of 10 could have been luck. The cause is not: pooled strata give OR k1 1.38 to 1.57 with intervals above 1 on shuffled marks in all ten runs.

IT2a has no marks, so its rows are degenerate (OR inf, "supported" in every control, negative included). That alone fails the controls in IT2a.

## Notes

- Draw-based values: every interval end and every control count. Odds ratios, rates and gap counts are exact.
- Two runs of each pass are byte-identical (`cmp` on the logs).
- Scribe-process reading, unchanged by this recount: a k1 excess of 2.2 in ZL's marks, none at k2, is a descriptive fact of one transcriber's marks. It does not show squeezing, since the hi / lo fill ratio (1.30, .56 to 2.91) cannot separate a squeeze from a line-end trait.
