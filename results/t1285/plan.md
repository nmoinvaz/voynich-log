# T1285 · Independent review of T739 (#888)

Base `6732d0efddd0c5af6ba4ef43d01cef9d731edd9d`. Use Python 3.10,
standard library, one low-priority process. The coordinator reassigned
the run to the Mac. No new observed statistic or reading.

## Separate the two stages

Before the first counts push, use only T739 plan, notes, report, F829
and the authorized definitions (T658, T708 and T721 plans, F740,
F796 and F811). Recompute the reported integer relationships, percentages,
steps, persistent thresholds, recommendations and post hoc gate labels.
Check the unrounded-expectation intervals against the rounded targets.
These checks test arithmetic, not independence of the inputs.

The texts do not uniquely determine the following values.

| Report lines | Values needing additional information |
|---|---|
| 17–32 | Ordered page IDs, pair counts, exact E, rounded goal where ambiguous, null SD and cut, three detection counts, three short and long false-positive rates at every target |
| 38–53 | Exact scaled E, achieved fixed and binomial means |
| 9–11 | Exact long rate maxima and resulting gate without the underlying draws |
| 59, 65–82 | Source membership, pairs, E, cuts, planted counts and false positives for the reference and post hoc units |

After pushing the arithmetic counts, inspect the original sources only
to specify missing conventions. Document them in `unstated.csv`. Write
an independent implementation. Never run or import the reviewed code.
Use the same random streams where recoverable. Keep both stages.

## Decision and tolerances

The deciding sample is **every** target in T739 report lines 17–32,
ordered by E. Apply the following tolerances separately at every row,
including the cases of zero and complete detection. Check the following
fields under the reviewed conventions.

| Deciding field | Required agreement |
|---|---|
| Target, pairs, fixed goal and integer cut | Exact |
| E and 1.37 E (L38–53) | Exact when printed to the original precision |
| Fixed, binomial and mid-p detection, each out of 200 | Absolute difference in proportions at most 3 sqrt(p(1-p)/200) |
| Fixed, binomial and mid-p false positives, each out of 200 | Absolute difference in proportions at most 3 sqrt(p(1-p)/200) |
| Each long false-positive rate, 10,000 draws | Absolute difference at most 3 sqrt(p(1-p)/10000) |
| Criteria L9–11 and recommendation L3 | Recompute exactly from the reported counts and unrounded rate maxima. Require the same pass flags and recommended design under the reviewed streams. |

Here p is the recount's own rate for that row. At either endpoint the
tolerance is zero. Use the printed rate when no full value is available.
Use counts over rounded percentages. Display checks compare the printed
percentages to the corresponding original integers exactly. Compute
adjacent changes in percentage points and the first E with at least
160 hits at every remaining row. Apply .055, 10 and 30 inclusively.
The run with the earliest persistent crossing among passing designs wins.

Report all remaining comparisons separately. For sample means use three
sample SDs divided by the square root of the trial count. For null SD
use three plug-in standard errors from the second and fourth central
moments. For reported rounded moments compare the recount at the same
precision. For maximum rates and adjacent steps report the source row
and use the corresponding rate tolerance or the sum for a difference.
Use exact agreement for derived values on identical samples. Apply the
same count, rate and display rules to descriptive rows where available.

Reference and post hoc rows, null SD, achieved means, step sizes from
fresh draws, prose rounding and F829 caveats cannot override the deciding
rows. Record discrepancies with source lines even on a pass. Support if
every deciding check passes, refute for a demonstrated deciding failure
under the reviewed conventions, otherwise leave undecided if a deciding
check cannot run. Compare two serial runs byte for byte before reporting.
