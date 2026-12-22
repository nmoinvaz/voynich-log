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

## Line inventory

| Reading | Main | Final | Main-assigned | Final-assigned | Main-omitted | Final-omitted |
| --- | --- | --- | --- | --- | --- | --- |
| ZL3b-A | 829 | 137 | 794 | 132 | 35 | 5 |
| ZL3b-B | 1432 | 420 | 1408 | 407 | 24 | 13 |
| IT2a-A | 820 | 158 | 788 | 151 | 32 | 7 |
| IT2a-B | 1440 | 435 | 1417 | 422 | 23 | 13 |
| GC2a-A | 780 | 143 | 747 | 138 | 33 | 5 |
| GC2a-B | 1377 | 459 | 1354 | 446 | 23 | 13 |

## Calibration on continuing lines

| Reading | Hand | Pages | Lines | Final | Word-SD | Null-SD | Mean | Variance | Mean-in-SE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ZL3b-A | 1 | 112 | 794 | 132 | 1.57229 | 0.0371981 | -0.099207 | 0.998323 | -1.40300 |
| ZL3b-B | 2 | 46 | 804 | 139 | 1.57132 | 0.0363870 | -0.046852 | 0.944407 | -0.66259 |
| ZL3b-B | 3 | 28 | 554 | 257 | 1.65303 | 0.0435327 | -0.007663 | 0.930206 | -0.10837 |
| ZL3b-B | 5 | 7 | 50 | 11 | 1.52806 | 0.1427483 | +0.122568 | 0.882424 | +1.73338 |
| IT2a-A | 1 | 112 | 788 | 151 | 1.54132 | 0.0377659 | +0.091714 | 1.226036 | +1.29704 |
| IT2a-B | 2 | 46 | 811 | 146 | 1.50341 | 0.0361948 | -0.047488 | 1.046286 | -0.67159 |
| IT2a-B | 3 | 28 | 555 | 265 | 1.57065 | 0.0435881 | -0.003253 | 1.002631 | -0.04600 |
| IT2a-B | 5 | 7 | 51 | 11 | 1.47138 | 0.1434023 | -0.038451 | 0.949706 | -0.54377 |
| GC2a-A | 1 | 112 | 747 | 138 | 1.56598 | 0.0387141 | +0.036845 | 1.063474 | +0.52107 |
| GC2a-B | 2 | 46 | 782 | 139 | 1.57412 | 0.0366905 | +0.046094 | 1.009748 | +0.65187 |
| GC2a-B | 3 | 28 | 529 | 296 | 1.69738 | 0.0439072 | -0.091151 | 0.979610 | -1.28907 |
| GC2a-B | 5 | 7 | 43 | 11 | 1.49303 | 0.1548979 | -0.018697 | 0.970776 | -0.26442 |

2400 draws. Mean -0.004628, variance 1.004565, maximum absolute text mean in SE 1.73338.

## Frozen recovery list

| Reading | Hand | Trials | Unplanted-negative | Min-upper | Max-upper | Detections | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ZL3b-A | 1 | 20 | 0 | -0.106225 | +0.038669 | 16 | testable |
| ZL3b-B | 2 | 20 | 1 | -0.122178 | +0.023234 | 19 | testable |
| ZL3b-B | 3 | 20 | 0 | -0.109835 | +0.028248 | 16 | testable |
| ZL3b-B | 5 | 20 | 2 | -0.213174 | +0.469598 | 4 | untestable |
| IT2a-A | 1 | 20 | 0 | -0.094075 | +0.033804 | 15 | untestable |
| IT2a-B | 2 | 20 | 1 | -0.123107 | +0.001806 | 19 | testable |
| IT2a-B | 3 | 20 | 1 | -0.135132 | +0.005974 | 18 | testable |
| IT2a-B | 5 | 20 | 1 | -0.128706 | +0.431392 | 5 | untestable |
| GC2a-A | 1 | 20 | 0 | -0.106401 | +0.055596 | 16 | testable |
| GC2a-B | 2 | 20 | 0 | -0.103482 | +0.016325 | 17 | testable |
| GC2a-B | 3 | 20 | 1 | -0.143555 | +0.078284 | 15 | untestable |
| GC2a-B | 5 | 20 | 2 | -0.215999 | +0.562029 | 5 | untestable |
