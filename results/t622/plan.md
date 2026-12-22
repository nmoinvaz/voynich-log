# T622 · Do high-scoring one-offs cluster on pages beyond paragraph openings?

Fixed before running #35 part 1. T385c and its follow-up failed their controls. Its exploratory
page counts (F405) used the top fifth. Here the target is the top twentieth. The question is
spatial concentration alone. A concentration cannot identify names, meanings or an insertion history.

## Sample and statistic

Keep T385's two B readings, paragraphs, full B word counts and T337 E1 scores (sum of the three
token_sides terms). Only mid-line words after the first line of a paragraph are eligible for ranking
or page exposure. Require the unplanted eligible one-off totals to match T385cx (ZL 1261, IT2a 1290)
before interpreting results. Rank one-offs globally by score, breaking ties with seeded random draws.
Take round(.05 n) highest. Repeat separately on tokens of types used 2–4 times for specificity.

Small expected counts on short pages make a chi-square unstable. Instead count pairs on the same page,
centered for page size **within each illustration section**. With m selected tokens in a section,
page counts c and page shares p of eligible positions, sum over pages and sections

    c(c−1) − 2(m−1)cp + m(m−1)p².

This compares the observed number of ordered pairs to the exposure model and removes the linear
contribution of large pages. Report the sum per 1,000 within-section ordered pairs. Test the upper
tail against 999 draws of m positions without replacement in each section, keeping section totals.
Use (1 + draws at least observed)/1000. A flag requires positive excess and p < .01.

## Calibration first

T385c's even plant was swamped by the original geography. For each seed 62200 through 62219,
shuffle body lines among body slots within illustration section before either plant. This leaves
each paragraph opening alone and keeps whole word neighborhoods, but scrambles page membership.
Insert new one-off words made of halves of two existing types as in T385c, rejecting collisions.
Use random distinct gaps inside body lines. Target 3% of the resulting body word count. Plant either
across all pages or on a random 20% of eligible pages. Recompute frequencies and scores from scratch.
Use the same shuffled background in both arms. Test 1% likewise for lower-rate sensitivity only.
Use deterministic separate random streams for placement, ranking and null draws.

In each reading require at least 16 of 20 concentrated 3% plants flagged and at most 2 of 20
even 3% plants flagged. Otherwise stop without scoring the manuscript. The 1% run cannot rescue
a failed gate. With passing gates, report clustering if both readings flag one-offs, no detection
if neither does, and otherwise disagreement. If either rare-word set also flags, withhold a claim
of specificity. The readings cover the same pages. Power on shuffled lines need not carry over
to unmodeled page differences in the manuscript.
