# T731 · Compare paragraph ends at similar line lengths

[Issue 334](https://github.com/nmoinvaz/voynich-log/issues/334). Exploratory.
Commit before calculating any new counts or contrasts. ZL3b-n section B
decides. Repeat in A and on GC2a's own samples for context.

## Lines and groups

Import T727 and reproduce its tables exactly. Keep its original split
paragraph-final lines in the T723 complement, original scale and target
D. Use each reading's own eligible samples. A marked locus has an uncertain
space in any original reading. Unmarked loci have none. Adjacent means
any reader puts a comma immediately before its own final token, which is
also the condition for a join inside its final comma-linked group. Identify
the last token separately in each transcription without assuming identical
spelling or matching boundaries. Count the analyzed reading's own adjacent
marks beside. Elsewhere means marked with no adjacent mark.

## Comparison

Match each marked line to unmarked lines on its page using the number of
readable words used in D. Prefer exact counts. Otherwise choose the smallest
absolute count difference with no cap. Keep every tie with equal weight
and allow control reuse. Leave a marked line unmatched if its page has no
unmarked comparison line. Subtract each match's mean unmarked D from its
marked D. Average equally over matched marked lines. Apply this to all
marked lines, adjacent and elsewhere separately. Give the exact-only
comparison beside, including empty groups. Report distance, ties, page
coverage, distinct controls, unmatched marked lines and unused controls.

For each contrast take 2,000 draws from Random(731), restarted per row.
Sample matched pages with replacement in first-seen order using choices,
as many as there are matched pages. Keep all matches on each sampled page
with multiplicity and recompute the line-weighted mean. Use linearly
interpolated 2.5th and 97.5th percentiles. The intervals condition on
which lines could be matched. The two subgroups may use different pages.

Apply the issue rule to the main matched rows. If the overall interval
contains zero, call line-length artifact. This label cannot prove the
absence of a difference. Otherwise call target-linked if the adjacent
interval lies above zero and the elsewhere interval contains zero.
Missing subgroups cannot establish that condition. Otherwise mixed.
If no overall estimate exists report untestable. An interval touching
zero includes it. Exact-only results do not change the call.

## Checks before new estimates

Require T727 and its prerequisite checks, then test exact priority, ties
at one distance on both sides, multiple exact controls, reuse, page
exclusion, unmatched lines, comma position, known positive and zero
contrasts, resampling weights and decision precedence on synthetic lines.
Retain runnable deliberate errors. Stop on any failed check. Require the
subgroup totals and line-weighted differences to reconstruct the pooled
comparison. Verify full matched counts against an independent enumeration
of same-page candidate counts. Commit controls before scoring.
