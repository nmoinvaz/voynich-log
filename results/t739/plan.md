# T739 plan: which plant gives a fair power gate for the seven-pair count?

Fixed before any detection count. Methods only: exchanged and planted data, no new observed statistic. The script is `scripts/t739_gate.py`; `fixture` passes.

## Units

- Sixteen random page subsets of ZL3b's line openers (T721's `margin` rows: a line's opener class under the opener above, page strata), sized by adding pages in a seeded random order (seed 739 + index) until the exact expectation E reaches 0.95 to 1.15 times the target. Targets: 3, 4, 5, 7, 9, 12, 15, 19, 24, 30, 38, 48, 62, 80, 104, 130. The actual E is reported. These sixteen drive the recommendation.
- Real units, post hoc and beside: T721's 452 post-stem pairs; T732's three mapped subsets (ZL3b and GC2a on M, IT2a on M3); T736's groups with at least 20 pairs in ZL3b and IT2a.

## Designs (same unit, null, cut and seed for each)

Statistic, exchange null (10,000 draws within pages, `Random(739 + ...)`) and plant swaps are T721's and T708's. Detection is out of 200 trials, each on a fresh exchanged copy; a plant that cannot reach its goal counts as not detected.

| Design | Planted total per trial | Detected when |
|---|---|---|
| fixed | round(1.37 E) | total at or above the cut, the first x with (1 + #null >= x)/10,001 < .05 |
| binomial | Binomial(n, 1.37 E / n), n the unit's pairs, drawn per trial; a goal at or below the copy's own total leaves it as drawn | total at or above the same cut |
| midp | round(1.37 E), the same plants as fixed | mid-p = (#null > x + half of #null = x)/10,000 < .05 |

The binomial design is read as a total with mean 1.37 E and its own sampling spread, as a real ratio of 1.37 would give, in place of re-weighting each draw.

## False positives

200 unplanted exchanged draws per unit are the issue's count. The rate is also estimated on 10,000 fresh unplanted draws (the first 200 are the reported count). Fixed and binomial share one test on unplanted data, so their false positives are equal.

## Rule

A design passes if, over the sixteen opener subsets sorted by E:
1. its false-positive rate (10,000 draws) is at most .055 at every size (.05 plus two standard errors of the estimate, since 200 draws give a rate no one can hold below .05 at sixteen sizes);
2. its detection never falls by more than 10 points from one size to the next larger;
3. its detection never rises by more than 30 points between neighbouring sizes.

The recommendation is the passing design with the smaller E at which detection is at least 80% (160 of 200) for that size and every larger one. If none passes, the report says so and names the nearest by criteria met. Then the real units are re-gated under the recommended design (testable at 160 of 200), labeled post hoc; logged verdicts do not change.

## Checks

`fixture` covers mid-p on a toy null, the binomial mean, the subset sizer, the criteria and the recommendation (a design with a 50-point jump fails; a smooth one passes; a design with a false-positive rate of .06 fails), plus T721's fixture.
