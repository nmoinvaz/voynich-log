# T620 · Where does hand 2 switch between k and t?

Fixed before running #34 part 2. F400's exploratory follow-up in
`results/t383/t383b.md` compares early and late page halves. Those halves do not locate a change.

## Sample and statistic

Use T383b's paragraph lines in Currier B with Davis hand 2, separately in ZL3b-n and IT2a-n.
Check the T383b2 mixed slot counts and page-half t observed/expected ratios to the published precision.
In each transcription, use T383's loop slots. Within each word with k and t collapsed, at each slot index,
subtract that frame's t fraction from the binary t mark. Keep frames containing both marks.
Sum residuals and counts over each numbered folio in book order, keeping both sides and panels together.
A gap is between successive represented leaves. Missing intervening leaves limit localization.

Scan every gap leaving at least four represented folios on each side. Maximize the T383b2 statistic,
the sum over sides of squared residual sum divided by slot count. Break ties toward the earlier gap.
Compare the maximum with 9,999 random orders of the whole folios, rescanning each order.
Use the upper tail with the observed result included. The null assumes exchangeable leaves.
Tabulate all gaps and report the best interval and both t ratios. This fits one step without testing
whether the actual change is abrupt or gradual.

A boundary means a change in Q (quire) or I (illustration section) between the bounding pages.
Test the union, and show each separately. Conditional on a change, move its position uniformly over
all eligible gaps. Report the exact fraction of positions at least as close to a boundary as observed,
using distance in represented gaps. This second null assumes equally likely change positions rather
than equal word counts. The two transcriptions concern the same leaves.

## Controls and decision

Seed 620 per transcription. For each of 20 trials shuffle marks within frame before planting.
Use the shuffled marks alone as a negative control. In a copy set each slot with probability .70
to k before the middle eligible gap (lower median) and t after it. Recompute frame rates and scan
both samples with 499 random orders each. Require at least 18 planted detections at p ≤ .01
within one gap of truth with t increasing and at most two false detections at p ≤ .01.
Check the boundary calculation on five artificial gaps with only the middle gap marked.
Require exact overlap probability 1/5 and one-gap tail 3/5. Stop before scoring if controls fail.

Require p ≤ .01 for order in both transcriptions and the same winning interval to call a localized shift.
Favor boundary alignment if that gap is a boundary with location p ≤ .05 in both. Count a shared
interior winner against exact coincidence. Otherwise leave alignment undecided. This is descriptive
evidence from a selected hand, without a claim about chronology or the cause.
