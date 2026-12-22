# T636 · Gallows openings by paragraph role (#245)

Do paragraph roles account for the low number of successive gallows openings?
Read ZL3b-n and IT2a-n as in T635. Use T586's D, order, pairs, opening
alphabet and gallows set unchanged. Keep consecutive lines of a page. Count
within a paragraph if the lower line is past its first line, across otherwise.

Assign roles in priority order only, first, last, second, middle on the retained
paragraphs. A two-line paragraph ends with a last line. Exchange whole lines
without replacement in each Currier section, illustration type and role. Also
run a secondary version within page and role. Positions stay fixed. Give the
fraction of lines in pools with at least two members for each shuffle.

Compute expectations by multiplying opening frequencies for unlike pools.
For like pools draw the second line without replacement. Check both against
all restricted permutations of short synthetic pages, including repeated
initials and two-line paragraphs. Also merge roles on each page and let the
lower line's flag travel with it as in T586. Require T635's within expectations
to match to 1e-8, its ZL across values to printed precision. Include mutations
allowing self-pairs and inverting the flag. Stop on an implementation failure.

## Calibration before scoring

Restart Python Random(636) per reading, section and null. Use 2,000 independent
permutations for the lower tail (one plus count at or below observed, divided
by 2,001). Take 20 fresh permutations from the continuing stream. For each,
test the unmodified text and a copy planted separately for within and across.
Break half of the target pairs, rounded up. Swap a randomly ordered endpoint
of an existing pair with a non-gallows line in the same pool. Forbid fresh
target pairs or overshoot. Repeat until the target is reached or no such swap
exists. Count an incomplete or empty plant as a miss. This preserves all pool
margins, so the original permutation distribution applies to both controls.
Check the swap on a known synthetic example and verify the reduction directly.

A detection requires O/E < 0.7 and p < 0.01. Require at least 18/20 planted
detections and at most 1/20 unplanted detections in each reading. Withhold
observed gallows statistics for a section and boundary type unless both
readings pass for that null. Report all calibration results and expectations.
Under the primary null call avoidance if both readings detect it, position
sufficient by the issue rule if both ratios are in [0.85, 1.15], else
undecided. Page results are descriptive and cannot change this decision.
Return nonzero if any calibration fails.

Separately report the ten directed pairs per section fixed by T586 F.all.top10
without reselection, for within, across and all pairs under both restrictions.
No inferential claim from those descriptive rows. The readings share pages.
