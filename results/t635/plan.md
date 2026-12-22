# T635 · Adjacent openings within paragraphs (#244)

Use T586's D, pairs, counts, stack and MI summaries unchanged. Both readings use
the same parameterized P-line reader as T632. For measured pairs, retain consecutive
lines on one page where the lower line is past its paragraph's first line. Keep all
such pairs for glyph ratios. Remove equal initials for the deciding MI statistic.
The fixed list of ten directed pairs per section is T586's published F.all.top10
from ZL, without reranking on a subset or on IT2a.

T586 shuffles line order independently on each page. Paragraph positions travel
with lines. T632's independent word draws within lines describe a different null.
For count expectations use the analytic analogue for T586. For a page of n lines
each ordered pair of distinct lines has probability 1/n of appearing consecutively
in that order. Count eligible ordered pairs by glyph, requiring only that the
second line carries a noninitial position, then divide by n and sum over pages.
Use this expectation for both gallows and directed ratios. Verify it by enumerating
all orders of small synthetic pages with repeated initials and paragraph starts.
Include a dropped self-exclusion mutation. MI is nonlinear, so use T586's 2,000
within-page shuffles and seed 586 for its mean and SD.

Controls first. On ZL, require the T586 pair counts and MI z within 1e−8 for
within and within_diff. Reproduce the original full-page gallows O/E and ten
directed pairs with their original simulated ratios to 1e−8. Stop if any check fails.

Replicate if both IT2a sections have MI z ≥ 4 after equal initials are removed,
gallows-to-gallows observed / expected < .7 and at least three fixed pairs with
ratio > 1.3. Not replicated if both MI z < 2, otherwise partial. Show the reverse
directions for context. The same physical pages underlie both readings. No test
of reading direction or word meaning is implied.
