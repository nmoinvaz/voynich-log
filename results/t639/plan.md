# T639 · Does q precede ch specifically on the next line? (#248)

Compare ZL3b-n and IT2a-n with T636's D, pools, role, edges and draw unchanged.
The primary null shuffles whole lines by page and role. Also use illustration
type and role within section. Use GC2a via T637 as a secondary reading.
The readings share pages. F321 tested lag for openings together. T586 and T636
already singled out this pair, so this is a follow-up on selected data.

R1 uses every same-paragraph adjacency. Subtract log O/E for ch above q
from log O/E for q above ch. R2 subtracts log O/E at lag two from log O/E
at lag one for q above ch. Use only paragraphs of at least four lines for R2.
For each ordered role pair with counts n1 and n2 across these paragraphs
in a section and reading, weight each lag-i observation by min(n1,n2)/ni.
Drop unshared pairs. Use the same weights for expectations and shuffles.
Use analytic pool means without replacement, natural logs, signed infinity
for one zero count and zero contrast for two zeros. No call for zero expectation.
Compare with >= in 2,000 shuffles (plus one numerator and denominator).
Restart Random(639) per reading, section and null.

## Calibration

Before scoring, check a synthetic page by full enumeration of the restricted
shuffles, including role weights and forward, reverse and skipped counts.
Verify that the imported shuffle preserves pools. Keep deliberate errors runnable.

Use the primary null for the decision and controls. In each ZL and IT2a section
draw 20 fresh shuffled texts from the continuing random stream. Target the nearest
integer to twice the primary adjacent q above ch expectation. In each text swap
a ch line into a random eligible position immediately after a q in the same
paragraph, using a donor from the recipient's page and role pool. Require a net
gain of one pair per swap. If above target, swap a ch out for a net loss of one.
Count an unreachable target as a miss. No selection on reverse or skipped pairs.

For each such text also make a clustering control at the identical target.
Gather a random fraction (uniform from zero to one) of its q and ch lines
together in randomly chosen whole paragraphs. Take paragraphs up to the
sampled line budget without going over. Distribute those q and ch lines in
random order, and shuffle the remaining lines across the remaining slots.
Use rejection sampling for the exact forward count, up to 2,000 attempts.
No condition on the reverse or skipped count. The clustering control
preserves total glyph counts and paragraph lengths but changes page and role
margins, so recompute expectations and randomization scores on each text.
Reuse the same 2,000 permutations of slots, independent of control generation.
Missing controls fail calibration.

Call a text ordered if both R values are positive at one-sided p < .01.
Require at least 18/20 ordered plants and at most 1/20 clustering controls
called ordered in each required reading and section. On failure report
calibration only and return nonzero. Otherwise ordered requires all four
calls, clustering requires neither p below .05 in any primary cell, else mixed.
Report other T586 directed pairs, type shuffles and GC2a only as exploratory
comparisons after passing calibration. No claims about meaning or production.
