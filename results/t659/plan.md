# T659 · Agreement on final glyphs

Register #268 before any new count. Use T653's ZL3b-n inventory of A and B
paragraph lines. Match IT2a-n and GC2a by page and numeric line. Keep T442
token boundaries and T637's GC conversion. Use T653's whole-word readability
and EVA glyph parser, taking the last unit of each word, including compound
units. Do not skip unreadable words to find another endpoint. Take each
reading's own last word regardless of token count. Keep single-word lines.

All lines with a readable last word in all three contribute to last-glyph
coverage and secondary comparisons. The paired test additionally requires
the first word readable in all three. Count agreement when all three final
glyphs match, once for the last word and once for the first word. Compare
last minus first in percentage points. Use T653's paired page bootstrap
with 2,000 whole-page draws, Random(653) and interpolated 2.5% and 97.5%
quantiles. Show A and B separately. Decide on pooled lines only. Less
reliable requires a gap at most −5 points with interval excluding zero.
As reliable requires the whole interval inside [−3,+3]. Otherwise undecided.

## Controls before comparison

Check right alignment, unreadable tokens, compound glyphs and final-word
joins on invented lines. Check perfect self-agreement on all ZL lines with
both endpoints readable. Use T654's control procedure with word-final glyphs
and Random(659). Select 5% without replacement to nearest integer. Replace
each with a different glyph drawn according to section-specific frequencies
of line-final glyphs. Change the last word in one arm and sample among all
readable words on the same lines in the other. For line endings require
a gap at most −4 points in all 20 trials. For all words require absolute
gap below two points in at least 18 of 20 trials. Stop if any check fails.
Require the T654 paired inventory and its pooled first-glyph counts before
using the three readings. Keep deliberate errors runnable.

## Secondary comparisons

On discrepant final words, report exact agreement after joining the last
two readable consecutive tokens in each reading. Also report whether
choosing one or two original tokens separately per reading permits a common
EVA suffix. Never search past an unreadable penultimate word.

On all unanimous line-final glyphs report the m fraction by section and
pooled. Show overlap when at least one reading gives m. Separately apply
T375 to ZL and IT on the same unanimous lines, including their in-line
tokens. Use T328 paragraph and gap treatment, T374 token positions, T375
smoothing and 500 head-wise position shuffles with Random(375) per run.
Exclude paragraph ends from its edge sample. Cross-check the m-only
calculation against the T375 routines on a small fixture and reproduce
F391 on unrestricted data at its printed precision. Require the pooled
unanimous-line centered excess in each reading within 20% relative to
+0.142 in ZL and +0.152 in IT. Neither secondary test changes the verdict.
