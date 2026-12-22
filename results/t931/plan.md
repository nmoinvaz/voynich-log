# T931 · Does F736 survive a change of vocabulary?

[Issue 534](https://github.com/nmoinvaz/voynich-log/issues/534), base 71ff7cb4.
Freeze T652's 21 admitted manuscripts. T929's blocks, roles, marked splits
and interior counters define both streams. Change the pool to each manuscript's
own vocabulary. Keep Berlin and Vienna on their explicit marks. No recruitment.

## Gate

Reproduce the T652 screen and score byte for byte, including its native controls.
Reproduce T929's inventory and slot changes. Test the opening calculation with
known counts and moments, require a changed count to fail, and test the verdict
boundaries. Hide within-line order by sorting each retained later line before
T641's controls. Use Random(641) anew per manuscript. On 20 shuffles require
at most one false pair and at least 18 recoveries of both planted letters.
Every manuscript must retain at least 1,000 later lines. Any miss stops the
study as control-failed. Commit the gate before calculating own opening counts.

## Decision

For each initial on at least 100 later-line tokens within a manuscript,
compute observed openings O and T641's exact expectation E and variance.
Each line with letter fraction p contributes p and p(1−p), respectively.
Require O/E ≥ 2.4 and z ≥ 5 on one letter and O/E ≤ 0.4 and z ≤ −5 on
another. Use exact comparisons and require positive variance. Supported
if none of the 21 manuscripts shows both, refuted at six or more, undecided
at one to five. Report eligibility, ratio and five-SD changes beside the
pooled results. No first-line or adjacency test on the changed stream.
