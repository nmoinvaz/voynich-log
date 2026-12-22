# T717 plan: is the long paragraph-final word shared by every hand?

Written and committed with the gate (`gate.md`), before any per-hand paragraph-final D. Computed so far: the line inventory, the calibration of the shuffle null on paragraph-final lines and the recovery list. None of them uses an observed D.

## Rule

- Manuscript statistics only. ZL3b-n primary, IT2a-n and GC2a beside (T693's three readings).
- Cells are T693's: hand 1 in the A pages, hands 2, 3 and 5 in the B pages, from the page's ZL3b `$H` and `$L` through T668's loader (`t693_hands.subset`). Lines on pages with no hand (f115r among them) are left out and counted. Every other (language, hand) combination is also run, beside.
- Lines, word units, the four-word minimum, the original last-word checks, split handling and the inventories are T667's and T663's, unchanged. The check against the pooled T667 inventories runs before any D.
- Statistic: paragraph-final D exactly as T667 computes it, the last word's length minus the mean of the other lengths on the line, divided by the cell's population word-length SD on its continuing lines (T693's SD), averaged equally over lines. Interval: T667's page bootstrap (2,000 whole-page resamples, seed 663, linear 95% endpoints).
- Power gate, first and frozen in `gate.md`: T693's method on paragraph-final lines. Within each cell, sort each paragraph-final line, shuffle it within the line (Random(717), restarted per cell), and add a shift to the last length, half the section's pooled D in T667 (A +.23 of the SD, B +.13). 20 trials. A cell is detected in a trial when its interval's lower endpoint is above 0. A cell detected in fewer than 16 of 20 is untestable. Unplanted detections are shown. The shift is continuous, and the script checks it moves the mean D by exactly the shift.
- Calibration: 200 shuffles per cell of the standardized mean against T667's exact within-line permutation variance (and its independent sums-of-squares check), with T667's limits (pooled mean within .05, variance .9 to 1.1, largest cell mean at most 3.5 standard errors). Stop if it fails.
- Decision, ZL3b: only the testable cells among hand 1 (A), hand 2 (B) and hand 3 (B) count. Untestable if fewer than two are testable. Shared if every testable interval lies above 0. One hand's if exactly one testable interval lies above 0. Mixed otherwise.
- Beside, descriptive: IT2a and GC2a decided the same way; hand 5 and every other cell; the same by section (T701's `$I`, cells split by section, with at least 20 paragraph-final lines, gated the same way); every untestable row is marked and does not enter a decision.

## Fixture

T693's and T668's fixtures, cell grouping by (language, hand), section grouping, the plant shift on a toy line, the detection and 16-of-20 thresholds, and the decision rule on eight interval sets. `--mutate=minus`, `zero`, `cut` and `pool` fail it. `--mutate=freeze` fails the frozen-gate check.

## Run

`scripts/t717_run.sh gate`, commit, then `scripts/t717_run.sh score`. One process at nice 10.
