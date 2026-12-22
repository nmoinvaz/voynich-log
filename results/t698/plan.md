# T698 · Can the comparison detect weaker opening pairs?

Register before any new pair count for [#301](https://github.com/nmoinvaz/voynich-log/issues/301).
Use only T665's ten passing manuscripts, in their frozen order. Check ZL3b separately.
An opening pair is the initial class of one line followed by the initial class of the next.

## Frozen controls

Use T665's fixtures, T652 screen, blinded blocks and class assignment. Require the exact
T665 inventory, class and eligibility lists and its recorded clean gate of at least 18/20.
Use T658's blinded ZL paragraphs, original classes and frozen eligibility. Keep all directed
pairs of distinct classes with exact mean at least five. Reuse T658's exact probability
tables and check each mean. First and second lines and the last line stay fixed. The middle
lines exchange only inside each block.

Use the T658 power loop with its multiplier replaced by 133/100. Round half up. For each
pair separately, generate twenty shuffled texts conditional on the target count with
Random(658) reset per manuscript. Check the constraints and apply Benjamini–Hochberg
at .05 to all eligible pairs using twice the smaller inclusive tail capped at one. Count
only hits on the planted pair in excess. An unreachable target gets zero detections. Report
the exact test's raw p at each feasible target. Check the loop against T658's original
1.70 procedure on a toy. A pair passes at 16/20 or better. A manuscript passes with at
least 16 passing pairs. Commit the full gate before reading the stored observed tables.

## Comparison

For passing manuscripts only, copy the observed counts, raw p and BH decisions unchanged
from T665. Do not recompute the calls. Beside each target show the observed O/E and flag
all pairs reaching 1.33, including their raw p. Compare the count to 1.33 times the exact
mean before rounding. Show the ZL gate separately. It cannot change the decision.

| Priority | Condition on passing manuscripts | Decision |
|---|---|---|
| 1 | Fewer than three pass | Unpowered |
| 2 | All have fewer than three BH excesses | Holds |
| 3 | At least a quarter have seven or more BH excesses | Fails |
| 4 | Otherwise | Mixed |

The gate counts opportunities to detect a single planted pair under a particular null.
A passing manuscript can still lack power for many individual pairs. The manuscripts
share sources and works. Each gets one vote by the issue rule.
