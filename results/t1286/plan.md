# T1286 · Herbal leaves on the same sheet (#889)

Commit and push before enumerating any leaves, pairs or scores.
Use voynich-log `b4be956eb2cbcaf8f40e3140e7b0e40d8ffa263a`,
the shared standard-library reader `scripts/t442_ivtff.py` and
`~/Source/voynich-log/dl/ivtff/`.

| File | SHA-256 |
|---|---|
| ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |

## Physical units

Use ZL3b page headers for both readings. Per IVTFF table 6, a physical
leaf is (`$Q`, `$F`) and its sheet is (`$Q`, `$B`). The first code
identifies the quire. Within it, a–f run inward from the front and
z–u inward from the back. The outer sheet has B=1. Validate the two
ends against the sheet number in the herbal sample. Cross-check the
same leaf number on recto and verso and any numbered panels. Do not
count a foldout panel as a separate leaf. Omit the named Rosettes view
from this herbal study.

Rank all surviving leaves within each quire in reading order by F,
before removing nonherbal leaves. Check against numeric folio order.
Distance is the absolute rank difference. Consecutive surviving leaves
have distance one even over a lost leaf. No missing text is imputed.

Require both sides, every panel tagged I=H and a single known Currier L
and Davis hand H throughout the leaf. Include herbal leaves of mixed
quires. For each edition pool its own P loci on the ZL pages, recto
then verso in file order. Use T442 primary alternatives, retain ligature
contents, split on dots, commas and drawing gaps, and accept only
whole tokens matching `[a-z]+`. Omit labels and non-paragraph loci.
Require a nonempty vector in that reading. Report omissions.

## Matched contrasts

Form unordered pairs within quire, hand and language. A shared B gives
conjugates. Use all different-B pairs at the same distance in that
same quire, hand and language as the comparison pool. A comparator may
share a leaf with the target. Do not relax an empty pool. List such
conjugates as unmatched and omit them from D. Record counts per stratum,
including those without a target. No optional facing-page analysis.

Use raw word frequency cosine. Each matched conjugate gets one vote in
D, its cosine minus the arithmetic mean of its own pool. Average those
contrasts. For each of 20,000 draws independently select a uniform
comparator for every target with replacement across draws and targets.
Keep the original pool means fixed and substitute the selected cosine
for the target. Count inclusive upper and lower tails separately, adding
one to numerator and denominator. Use stable sums and compare unrounded
statistics. No matched contrasts means no test.

## Control before any observed score

Test the parser, exclusions, distance, cosine, tie counting and verdict
on fixtures. For each of 20 independent trials per edition start with
the original tokens. For each eligible conjugate pair (including
unmatched pairs) choose the receiving side of the pair by a fair coin.
Replace 5% of that leaf's positions, rounded half up, sampled without
replacement. Draw donor tokens uniformly with replacement from the
original partner. Rebuild the whole set of vectors and comparison pools
on the planted corpus. Keep eligibility fixed. Use the same test and
20,000 fresh draws. Report trial results and the gate before scoring.

Use Python Random. ZL3b and IT2a have base seeds 1286000 and 1287000.
Use base plus trial number (1–20) for replacement and base plus 100 plus
trial number for the null. The observed test uses base plus 100 alone.
Sort pairs by numeric folio and strata by quire, distance, hand and L.

Both readings must reach upper p < .01 in at least 16 of 20 trials.
Otherwise report control-failed and withhold D and both observed tails.
After a pass only, support if D > 0 and upper p < .01 for both, refute
if D <= 0 and upper p > .5 for both, otherwise undecided.
Reproduce all authorized outputs twice and compare bytes.

## Scope

T292 and T301 already compared partner leaves against fitted distance
curves (F294 and F303). The present check uses direct matches and a
different similarity measure. Both readings concern the same leaves.
The planted test measures sensitivity on this corpus. It does not
calibrate false positives or prove the order in which sheets were written.
