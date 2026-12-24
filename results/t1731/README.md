# T1731: do medieval scribes lean by page in their own variant spellings?

**Verdict: undecided.** Only 1 of 38 manuscripts passes the power forecast, and the rule needs 5. The
test stopped there. No positive control was run and no `z` of any manuscript was computed, so this says
nothing on whether scribes lean by page. Rule and choices: [plan.md](plan.md).

## Deciding values

| Value | Result | Bar | Outcome |
|---|---:|---:|---|
| Manuscripts that pass the forecast | 1 (H1) | at least 5 | **undecided** |
| Positive control | not run | 18 of 20 | |
| Share of qualifying manuscripts above their null q99 | not computed | half, or none | |

## Why so few

| Source | Manuscripts | With twins | With cells | Qualify |
|---|---:|---:|---:|---:|
| CREMMA, Latin | 21 | 0 | 0 | 0 |
| German | 4 | 2 | 0 | 0 |
| Herne, Middle Dutch | 13 | 11 | 6 | 1 |

* **Latin is untested.** The CREMMA transcriptions record no expansion, so no abbreviated word can be
  matched with its full form. The issue's rule needs that match.
* A cell is one twin on one page and needs `V` of 2 or more, about 8 tokens of one word on a page. Only
  frequent words reach that.

The manuscripts with cells, from [forecast.json](forecast.json). Power is the number of 1,000 planted
copies above the null 99th percentile. The bar is 970.

| ID | Twins | Cells | Tokens in cells | Null q99 | Power | Qualifies |
|---|---:|---:|---:|---:|---:|---|
| H1 | 147 | 282 | 4,326 | 1.19 | 1,000 | yes |
| H11 | 32 | 29 | 348 | 1.69 | 487 | no |
| H13 | 75 | 13 | 127 | 2.05 | 191 | no |
| H8 | 2 | 4 | 112 | 4.60 | 162 | no |
| H5 | 50 | 5 | 68 | 2.98 | 126 | no |
| H4 | 22 | 1 | 10 | 5.91 | 36 | no |

Twin lists, token counts and every cell's `V` for all 38 manuscripts are in
[counts.json](counts.json).

## The other reading of "cell" (post hoc, decides nothing)

The issue says "cells of page by twin". The plan took that literally. T1663's cells instead pool all
twin words of one kind on a page. Read that way, each page is one cell. This forecast was made after
the stop, from counts alone ([pooled_forecast.json](pooled_forecast.json)).

| ID | Cells (pages) | Power | Qualifies |
|---|---:|---:|---|
| H1 | 121 | 1,000 | yes |
| H11 | 103 | 1,000 | yes |
| H12 | 331 | 1,000 | yes |
| H13 | 184 | 1,000 | yes |
| H4 | 82 | 970 | yes, at the bar |
| H5 | 82 | 1,000 | yes |
| H8 | 2 | 181 | no |
| H9 | 1 | 32 | no |

| Reading of "cell" | Manuscripts that qualify | Test |
|---|---:|---|
| page x twin (the plan's, decides) | 1 | undecided |
| page, all twins pooled | 6 | would be decidable |

No `z` was computed under either reading, so a follow-up with pooled cells is still blind. It would
have two limits from the start:

* All six are Middle Dutch and from one project. Most of its regions are machine readings (H12: 750 of
  752 matched regions). A reading that drops abbreviation marks on faint pages would look like a page
  lean.
* One planted lean shared by all twins is what pooled cells see best.

## Notes on the plan and the data

* The plan chose page x twin with T1663's `V >= 2` floor without forecasting what it would leave. The
  floor and the cell together decided the outcome.
* Twins are rare in some large manuscripts because mid-line spelling is nearly fixed. H7 has 25,493
  expanded abbreviations mid-line and only 7 twins. A check after the counts were committed (no script
  kept) found that H7 writes `den` and `ende` in full almost only as a line's first or last word.
* That check also printed form totals per manuscript for H1, H3, H7 and H13. It read no page value.
* Since no `z` exists, nothing here compares with the Voynich's 3.54.
* No bar was changed.

## Commands

From the repository root, Python 3.14 standard library, `nice -n 10`, at most 2 processes. `<dl>` is
`~/Source/voynich-log/dl`.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1731.py check` | 0 |
| `PYTHONHASHSEED=0 python3.14 -B -s scripts/t1731.py counts <dl> results/t1731` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1731_parts.sh forecast <dl> results/t1731 <scratch>` | 0 |
| `sh scripts/t1731_pooled.sh <dl> results/t1731 <scratch>` (post hoc) | 0 |
| `sh scripts/t1731_repeat.sh <dl> <scratch>` | 0 |

The repeat makes `counts.json`, `order.json`, `forecast.json` and `pooled_forecast.json` again under
`PYTHONHASHSEED=1`. All four are byte-identical. The loader checked every hash in T1616's
`SHA256SUMS` on each run.
