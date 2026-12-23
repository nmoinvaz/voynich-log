# T1582 plan: recount of T720 (items 6 and 10 by hand)

Written and committed before any count.

## Sources read before this file

- Issue #1185, results/t720/ (score_tables.md, plan.md, ORDER.md, gate_table.md and the non-log JSON and JSONL files).
- results/t692/ score_tables.md, plan.md, ORDER.md (taken as the T692 report).
- T720, T692 and F826, F827 rows. Also the T328, T357, T358, T389, T402, T459, T549, T668 and T796 task rows.
- One-line or short docstrings only (awk command of the brief) of t328, t358, t389, t402, t459, t549_glance_habits,
  t549_report, t668, t357, t692_common/gate/graph/report/score and t720_ctrl10/diag6/gate/graph/lib/real/report.
- The head of ZL3b-n.txt. No script body.

The logged values are therefore known to the writer. No parse choice is tuned to an item value. The line and word counts
per hand stated in results/t692/plan.md may be used to check the loader.

## Parse (blind reading)

IVTFF: paragraph loci (locus type P), hand from ZL's page `$H` (both readings), f115r and pages without a hand left out.
Comments `<!..>` and tags removed, `<->` and `<~>` and `.` and `,` split words, `[a:b]` takes a, ligature braces and `@n;`
removed (letters kept), words reduced to a-z, empty words dropped. Glyph = one EVA letter. The logged loader (letters
inside `{...}` deleted) and the committed one (kept) are both run. Cells 1A, 2B, 3A, 3B, 5B, A-1A by Currier `$L`.

## Counts

1. Lines, words, words of 2+ glyphs per hand and cell.
2. Item 6: peak, z0, O/E at d = -2, 0, +2, pair count, exact-expectation peak, page bootstrap, pooled and per hand.
3. Item 6 pooled calibration (base, halfway, frac, added, planted, relative error) and the 15-base diagnostic.
4. Item 6 design check: T692's 20 unplanted and 20 half-plant (and full-plant) texts per hand, bar and counts.
5. Item 10: real value, window SD, page bootstrap per cell; q per layout; 20 bases and 20 half plants per cell; scaled
   bar; detection count; gate; verdict; six Bible controls with 20 shuffles.

## Tolerances

- Line, word and pair counts, verdicts and gate labels: exact.
- Exact expectations (exact-expectation peak): equal to the last printed digit.
- Draw-based values: |T720 - recount| <= 4 * sqrt(SE_T^2 + SE_own^2) + half the last printed digit. JSON values are
  printed in full, so their half digit is negligible.
  - Permutation O/E, peak, z (1,000 draws): SE of O/E = O/E * sd_perm / (mean_perm * sqrt(1000)); peak combines
    d = 0 and half of d = -2, +2; SE_z = sqrt((1 + z^2/2) / 1000). SE_T = SE_own.
  - Window values (200 windows): SE = window SD / sqrt(200).
  - A single planted or base text: SE = SD over that run's 20 (or 5, 6, 15) texts, SE_T from T720's where stored.
  - Means over n texts: SE = SD / sqrt(n). SDs: SE = SD / sqrt(2(n-1)).
  - 95th percentile bars and bootstrap interval ends: SE by 2,000 bootstrap resamples of the own draws. SE_T = SE_own.
  - q, frac (calibrated on draws): SE = SE of the calibrated mean divided by the local slope of value against q or frac.
  - Counts of 20: pooled share, pbar = (hits_T + hits_own + 1) / 42, SE = sqrt(pbar(1-pbar)/20) for each run.
  - Percentages derived from draws (relative error): SE propagated from the planted and base means.
- A gate or check decided by one draw is judged by the same rule, not as exact.
- Set or dict order: none is expected. If found, hash seeds 0 to 4 are run and the spread judged.

## Deciding rows

- Loader: words per hand and cell (ZL3b and IT2a).
- Pooled ZL item 6 peak and z0, pooled ZL item 10 A and B.
- Item 6 calibration: base, halfway, planted, relative error, outcome (fails 10%); diagnostic base mean and SD.
- Item 6 design check: half-plant counts for ZL3b and IT2a hands 1, 2, 3, and the outcome (each below 16).
- Item 10: q for A and B; real values of cells 1A, 2B, 3B (both readings), 3A and 5B (ZL3b); scaled bars; half-plant
  counts; gate outcomes; verdict "shared"; six Bible real values and bars, and that each clears its bar.

Every other number is reported in checks.csv with deciding = no.

## Decision rule (issue #1185)

supported if every deciding row passes and the gate outcomes and the call follow (item 6 control-failed, item 10 shared);
refuted if one deciding row fails, with the case; undecided if a check cannot run.
