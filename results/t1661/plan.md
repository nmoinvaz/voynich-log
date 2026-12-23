# T1661 · Drift on words that three readers transcribe alike

Issue #1264. Base 14af6c4ca43a897d966866823d3ef1f5780b1ad6.
New transcription test. Fix the rule before the count stage.
Append the forecast before any observed position statistic.
The original T1607 test and the three readings of these same
pages are known. Agreement by position has not been measured here.
T646 notes that the GC conversion was learned using ZL and IT.
A positive result can establish persistence under a filter. It
cannot by itself prove a cause or rule out a shared reading bias.

## Alignment, counts and masks

Use DATA/ivtff with ZL3b-n, IT2a-n and GC2a-n. Use T1607's
loader and the GC entry in results/t442/t442b_tables.json.
Require @ or + P loci in each reading, matched by page identifier
and numeric locus. Keep the first reading of alternatives, remove
tags and comments, retain brace contents, split at drawing gaps,
dots and commas, render native units, strip apostrophes and drop
words with native ! or ? or rendered ?. Require four or more kept
words per reading. Reject duplicate keys. Align only equal kept
lengths. Match by index without searching for a better match.
Report as a sensitivity check the subset with no dropped slots.

Select twins on the full eligible IT2a lines before alignment, using
T1607's counts of inner words. For both types require at least 30.
Initial ch against sh, initial o against qo, and one t replaced by
k anywhere. Count a token once per twin membership for D. Also count
distinct slots. Freeze all line and token counts, by family and twin,
before using any position beyond the necessary edge exclusion and
index match. Exact three-way word identity defines agreement.

## Statistic and null

Use IT2a as reference. Use its original kept line length even for
the agreed subset. Score inner tokens only. Rightwardness is word
index from zero over full length minus one. For each twin with both
forms present in the relevant sample, take mean rightwardness for
ch, o or t minus that for its partner. Pool these differences with
weights equal to their combined token counts, including across
families. Compute the same D on all aligned twin tokens. Report
agreed D divided by all D. If all D is nonpositive, the relative
claim is undefined. In that case report mixed unless p alone
refutes. Missing D or a degenerate null stops scoring.

For the agreed statistic shuffle each line's inner slots jointly,
keeping labels and agreement attached and both edges fixed. Include
all other inner slots as possible destinations. Start from sorted
bags so no actual ordering enters the null or the controls. Use
10000 permutations seeded with 1661. Use T1607's directional
upper tail (1 + number at or above the statistic within 1e-12)
divided by 10001. For the null-only forecast add .035 to each
null draw. Require at least 97% with p strictly below .01. This
estimate omits variability from planting. Failure gives control-failed
and stops before the control or the manuscript.

## One-arm control

On each shuffled copy move agreed first forms rightward in
expectation. Each interior slot carries its signed coefficient in
pooled agreed D, zero for noncontributors. Within each line pair
highest with lowest, next highest with next lowest and so on, with
no slot reused. Orient each pair independently with probability
p, putting the higher coefficient to the right. Otherwise leave
the random order. One orientation adds the coefficient difference
divided by six in expectation. Two distinct random inner ranks
have mean absolute distance one third in full-line units and
only half the random orders change. Set p to .035 divided by
the sum of these expected gains. Fail for insufficient capacity.
This plants the pooled statistic and preserves joint memberships.
Seeds are 1661:plant:k for k starting at zero. Compare to the same
null. At least 18 of 20 copies must give p below .01. Commit and
report the control before scoring. Otherwise stop as control-failed.

## Decision and diagnostics

Support if p < .01 and agreed D is at least .75 of positive all D.
Refute if the share is under .25 or p > .05. Otherwise mixed.
No adjustment of the rule after any value. Report per family and
per twin, with the agreed and all denominators. Show disagreement
by fifth, using min(4, floor(5 times rightwardness)). Pool distinct
IT twin slots for the overall disagreement rate. For each reference
twin record both other readers' forms as first form, partner or
other. Also identify a lone dissenting reader, including IT, when
two agree. Keep three-way splits separate. Tabulate by family and
fifth. Retain the other label for a different spelling. Diagnostics
have no vote.

Use one worker at niceness 10. Repeat reached stages and compare
output bytes. Use ordered inputs. Check hash seeds 0–4 if hash
order matters.

## Forecast frozen before observed D

Counts at 869de588. Null implementation at ca0be8af. The aligned
sample contains 1618 lines. The agreed pool contains 5425 twin
memberships. Coefficients for all memberships of a slot are summed
before permutation. Subtracting .5 from every slot position cancels
between the two means of each twin. Lines with no variation in the
coefficient then contribute exactly zero. Written order was removed
before the forecast.

| Varying lines | Draws | Mean | Exact SD | Sample SD | 99th percentile |
|---:|---:|---:|---:|---:|---:|
| 1342 | 10000 | −.00005270 | .00649391 | .00655001 | .01489369 |

| Shift | Passing | Forecast | Required | Outcome |
|---:|---:|---:|---:|---|
| +.035 | 9991 | .9991 | .97 | Proceed to control |

The exact variance check uses the product of sums of squared
deviations for coefficients and positions divided by inner length
minus one, summed over lines. The forecast, based on shifting the
null, does not replace the separate control. No real D has been
examined.
