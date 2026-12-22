# T787 report: do the four pages of one sheet match in text size? (exploratory)

Plan hash: `0e706f6ebb7a366adc27f9ce62544c8a0f8e8a81c4cf8e09103a78cbb083a44d`. Plan, counts and both bases' gates were committed before any observed S.

## Call: **sheet**

## Counts

| Cell | Sheets | Pages | Lines | Sheets at position 1 / 2 / 3+ | Base 1 pools (sheets alone) | Base 2 pools (sheets alone) |
|---|---|---|---|---|---|---|
| pooled | 26 | 104 | 1808 | 9 / 8 / 9 | 16 (9) | 6 (0) |
| A | 16 | 64 | 897 | 6 / 4 / 6 | 9 (4) | 3 (0) |
| B | 10 | 40 | 911 | 3 / 4 / 3 | 7 (5) | 3 (0) |

## Gate: pages moved 25% to the sheet mean, against the 5th percentile of 20 bases (16 of 20 needed)

| Base | Cell | Sheets | Bar | Null mean | Planted median | Detected | Gate |
|---|---|---|---|---|---|---|---|
| 2 | pooled | 26 | 1299.0 | 1443.2 | 1071 | 20/20 | pass |
| 2 | A | 16 | 489.9 | 541.0 | 402 | 20/20 | pass |
| 2 | B | 10 | 746.9 | 876.3 | 670 | 20/20 | pass |
| 1 | pooled | 26 | 811.9 | 858.9 | 655 | 20/20 | pass |
| 1 | A | 16 | 494.6 | 536.6 | 398 | 20/20 | pass |
| 1 | B | 10 | 295.8 | 330.7 | 257 | 20/20 | pass |

## Observed S (low = the four pages alike)

| Cell | Base | Sheets | S | Null mean | Bar (5th pct) | S against null mean | Against the bar |
|---|---|---|---|---|---|---|---|
| pooled | base 1 | 26 | 792 | 858.9 | 811.9 | -7.8% | below |
| pooled | base 2 | 26 | 792 | 1443.2 | 1299.0 | -45.1% | below |
| A | base 1 | 16 | 477 | 536.6 | 494.6 | -11.1% | below |
| A | base 2 | 16 | 477 | 541.0 | 489.9 | -11.8% | below |
| B | base 1 | 10 | 315 | 330.7 | 295.8 | -4.7% | not below |
| B | base 2 | 10 | 315 | 876.3 | 746.9 | -64.1% | below |

## Beside: S split into same-leaf pairs (2 per sheet) and cross-leaf pairs (4 per sheet)

| Cell | Base | Pairs | S part | Null mean | Bar (5th pct) | Against the bar |
|---|---|---|---|---|---|---|
| pooled | base 1 | same leaf | 262 | 282.6 | 249.8 | not below |
| pooled | base 1 | cross leaf | 530 | 576.3 | 543.2 | below |
| pooled | base 2 | same leaf | 262 | 469.6 | 379.7 | below |
| pooled | base 2 | cross leaf | 530 | 973.6 | 843.9 | below |
| A | base 1 | same leaf | 149 | 178.9 | 158.8 | below |
| A | base 1 | cross leaf | 328 | 357.7 | 329.9 | below |
| A | base 2 | same leaf | 149 | 177.9 | 158.4 | below |
| A | base 2 | cross leaf | 328 | 363.1 | 325.8 | not below |
| B | base 1 | same leaf | 113 | 104.6 | 70.9 | not below |
| B | base 1 | cross leaf | 202 | 226.1 | 192.0 | not below |
| B | base 2 | same leaf | 113 | 283.4 | 219.8 | below |
| B | base 2 | cross leaf | 202 | 592.9 | 477.6 | below |

## Notes

* Pooled S is 792 against a base 1 bar of 811.9: below by 19.9, -7.8% against the null mean. The bar is a 5th percentile of 20 bases, a coarse cut, and the margin is thin.
* Base 2 does not hold quire, so its null mixes quires and its bar (1299) sits far above base 1's (812). Pooled S is -45.1% against its null mean there. The base 2 pass is the weaker of the two; base 1 is the one that holds quire scale.
* The call follows the issue's order. Cells A and B do not enter it. A is below both bars. B is below the base 2 bar only (its base 1 S of 315 is above the bar of 295.8).
* Same-leaf pairs (2 per sheet) in the pooled cell are not below the base 1 bar (262 against 249.8) while the four cross-leaf pairs are (530 against 543.2). The leaf split has no gate and 26 sheets; do not read it as leaf against cross-leaf.
* Base 1 leaves 9 of 26 sheets alone in their stratum, with their own sizes in every base. Those sheets add the observed S to the null, so base 1 is conservative; base 2 has none alone.
* The 25% plant is a large effect (tuned on the gate: B failed at 15%). A call of sheet means S is below chance at that bar, not that the effect is that size.
* The sheet and position are not separated for the pages' common cause. Pages of one sheet were also laid out around drawings drawn on the same sheet; text size and drawing size are not told apart here.
* Scaled bars proved lenient in T719 and T720 (Bibles clear them). The 5th percentile of 20 bases is a coarse cut.

