# T787 plan: do the four pages of one sheet match in text size? (exploratory)

Issue #390, branch runs/i390-t787 from origin/main (7154f35c). Runner dh170. Frozen before the gate and before any observed S. Script: `scripts/t787_sheet.py` (selftest, gate, score).

## Rule (issue body, with the fixes below)

Exploratory. No observed S has been computed. Before the rule was fixed I saw sheet counts, page sizes (6, 13 and 53 lines, min, median, max, over 34 sheets before the innermost drop) and the base 1 gate, on which the plant size was tuned (25% moved; B fails at 15%, 17 of 20 at 20%). Base 2 and its gate are new.

* Reading: ZL3b-n only. IT2a and GC2a give the same sheets, pages and P-line counts. Hands from `$H`, language from `$L`, illustration from `$I`, quire from `$Q`, sheet from `$B`, leaf half from `$F`.
* Pages: `$Q` not T, `$B` and `$F` present, `$L` A or B, `$H` 1 to 5, at least one P line. Page size = lines whose locus type starts with P.
* Sheet: a (quire, `$B`) holding all four pages (`$F` a-f and u-z, each r and v), one language, the innermost sheet of each quire dropped (its two inner pages are consecutive in the file). 26 sheets, 104 pages, 1,808 lines; the gate refuses to run if the counts differ.
* S: over sheets, the sum of the six pairwise absolute page-size differences. Low = alike.
* Base 1: sizes exchanged among the pages of the same quire x hand x language x illustration stratum.
* Base 2 (quire position held): sizes exchanged among the pages of the same language and the same sheet position counted from the quire's outside (1, 2, 3 or more), so strata span quires.
* 20 bases per cell and base, `random.Random(787)` started fresh for each base and cell: first the 20 unplanted bases, then the 20 planted bases.
* Bar: 5th percentile (linear) of the 20 unplanted S. Below = strictly less.
* Plant: on each planted base, each page's size moved 25% of the way to its sheet's mean, rounded with Python `round`. Gate: planted S below the bar in 16 of 20, per cell and base, committed with the counts before any observed S. A failing cell is untestable.
* Cells: pooled (26 sheets), A (16), B (10).
* Beside: S split into the two same-leaf pairs (page 1-2 and 3-4 of the sheet) and the four cross-leaf pairs, each against the 5th percentile of the same bases; cells A and B beside the call. No plant and no gate for the split.

## Fixes made while writing the script (the rule left them open)

1. `$B` counts from the outside (checked on quires A, B and C: 1 holds the first and last leaves, the innermost number the middle pair). Position = `min($B, 3)`.
2. Base 2 pools sizes of whole pages across side, quire, hand and illustration; only language and position hold. Because quire is not held, a quire-scale effect shows in base 2 but not base 1, and a sheet call needs both.
3. Each cell and base draws its own bases. A sheet alone in its pool keeps its own sizes; `counts.json` lists how many are alone.
4. The innermost sheet is the one whose second and third pages are consecutive in the file's page order.

## Call (pooled cell, applied in this order)

1. untestable if the base 1 gate fails.
2. absent if pooled S is not below its base 1 bar.
3. sheet if pooled S is below its bar under both bases and the base 2 gate passed.
4. sheet or position otherwise (below under base 1 only, or the base 2 gate failed).

## Order of work

1. Commit this plan, `plan.sha256` and the script. `selftest` passes and six mutants fail it.
2. Run `gate` (base 2 first, then base 1). It writes counts and gate files and never computes the observed S. Commit them.
3. Run `score` (refuses unless the hash matches and every gate file exists).
4. Report with every table and one SVG. State that scaled bars proved lenient in T719 and T720 (Bibles clear them) and that the call rests on a 5th percentile of 20 bases.
