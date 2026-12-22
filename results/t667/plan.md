# T667 · Last-word length with an exact shuffle null

Adopt [T663's plan](../t663/plan.md) in full, changing only the shuffle
control as registered in #276. No observed D was computed in T663.
Keep the 21 frozen manuscripts and six readings by section, split and
readability rules, retained lines, word units, fixed population SD,
random seeds, plants, page bootstrap, secondary comparisons and decision.
Import the merged T663 readers and statistic. Check the earlier inventory,
split totals and planted results against [T663](../t663/tables.md).

## Replacement control

Work on sorted line multisets. Each line's expected contrast under a
uniform within-line permutation is exactly zero. For lengths x and
word count n, the line variance in squared length units is

    (n Σ x² − (Σ x)²) / (n − 1)².

Divide by the squared text SD, sum over eligible lines and divide by
the squared line count. Verify T663's exact null SD against this identity.
For each text initialize Random(663) and shuffle each eligible line once
per trial, for 200 trials. Divide each trial's mean D by the text's exact
null SD. Pool all 5,400 standardized values with equal weight. Require
absolute pooled mean ≤ 0.05 and pooled population variance in [0.9, 1.1].
Report each text's mean of the standardized values and that mean in
standard errors (multiply by √200). Require the latter within ±3.5 in
every text. Keep T663's twenty plants per selected text on the same
first twenty shuffles and require every trial to pass. Exercise runnable
mutations. Stop before observed D if any control fails.

## Measurement after controls

Report mean D, its 95% whole-page bootstrap interval and mean D divided
by the exact SD of a single shuffle, for every main sample. Only the
T663 comparison of the two ZL means and page intervals with the manuscript
range decides unusual, ordinary or between. Report the auxiliary samples
separately and graph the primary comparison. If the check fails, show
the control graph instead.
