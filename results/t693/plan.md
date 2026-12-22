# T693 · Is the short final word in B shared across scribes?

Fixed before new counts. T667 reported section aggregates. No per-hand D enters the
eligibility or plant calculation. Append the gate table here and commit before scoring.

## Samples

Import [T667](../t667/plan.md) and its T663 readers and [T668](../t668/plan.md).
Keep T667's source files, section vocabularies, paragraph rules, original last-word
readability, split checks, word units and four-word minimum. Check all six inventories.
Map every reading by page to the ZL3b-n header hand through T668. Keep B pages for
hands 2, 3 and 5 separately and A pages for hand 1. Use ZL's header even on f85r2.
Report omitted lines. Keep paragraph-final lines separate.

Within each reading, section and hand use the population SD of all word lengths on
eligible continuing lines. Hold it fixed for all shuffles, plants, paragraph ends and
page resamples. D subtracts the mean of the other lengths from the last length and
divides by that SD. Average over lines. Use T667's 2,000 whole-page bootstrap draws
with replacement per interval, seed 663, and linearly interpolated 95% endpoints.

## Gate

Check hand assignment, threshold cases, D, units, split handling, page resampling
and a known planted shift. Keep deliberate errors runnable. Use T667's exact
within-line permutation variance and its independent sums-of-squares check. For
each continuing sample, start Random(663) and shuffle each sorted line on each
of 200 draws. Check the pooled standardized null means and population variance
and each text's standardized mean in standard errors with T667's unchanged limits.
Stop if calibration fails.

In each of the first twenty permutations replace the shuffled last length on each
line by that length minus .12 of the fixed word SD. This is a continuous additive
plant. Check the exact −.12 shift in mean D. Count detections with the upper
page endpoint strictly below zero, also showing unplanted negatives. Require at
least 16 of 20 per hand and reading for testability. Recompute and check the
committed gate before measuring any per-hand D.

## Decision

Only testable ZL B hands decide. Fewer than two gives untestable. Shared requires
all testable hands' intervals strictly below zero. One hand's requires exactly one
below and all other testable intervals containing zero. Otherwise mixed. Check the
original pooled T667 contrasts before scoring hands. Show hand 1, IT2a and GC2a,
paragraph-final lines and any underpowered rows separately as descriptive only.
No paragraph-end interval or underpowered result affects the decision.
