# T711 · Uncertain spacing after an initial y or t

Register before observations on [#314](https://github.com/nmoinvaz/voynich-log/issues/314).
ZL3b-n and GC2a carry separate uncertainty marks. IT2a lacks them.

## Clarified unit

The issue says to look for a comma inside a word token. T680 and T704
actually split tokens at every comma, making that event impossible.
The coordinator approved this unit change before the run. Keep T704
variant ii's line sample and split removals. Check against its imported
records and published counts. Keep the native separators from T442 and
T680. Only after selecting the lines, group the remaining comma-linked
pieces into analysis tokens. Retain a flag at every join. Count EVA
glyphs within each piece before joining so a comma cannot disappear
inside a newly formed compound. Periods and drawing breaks separate
tokens. A removed leading piece stays removed. Omit any group containing
an unreadable piece. Do not promote its neighbor to an opening slot.

Compare the first token against internal tokens. Exclude the last token
to avoid T680's right-margin effect. Ignore single-token lines. Pool A
and B. For the primary comparison use tokens starting in y or t with at
least two glyphs. Mark a success for an uncertain join after glyph one.
Beside it give each of y, t, o, d, q, ch and s separately and repeat
every comparison at glyph two, requiring at least three glyphs. These
are transcription judgments. They do not measure actual gaps on a leaf.

## Gate first

Use T680's Mantel–Haenszel odds ratio and upper tail. Each page is a
stratum. Count marked and plain first tokens and marked and plain internal
tokens. Within pages uniformly exchange the outcome labels, fixing both
margins. Sampling the overlap of the two fixed sets is equivalent. Check
by enumerating a small example. Use Random(711) reset per comparison for
10,000 draws. Use inclusive upper p with one added to both counts.
Treat positive over zero as infinity. A comparison with no possible
informative page is untestable.

Use only pooled y/t at glyph one in the gate, on margins alone. For each
reading, with Random(1711), exchange the outcomes on twenty bases. From
each move marks within page by swapping first and internal outcomes in
random order toward OR 2. Follow T680's nearest crossing, choosing the
nearer side and keeping the earlier on ties. Require the target to be
bracketed and p < .05 for a detection. Report both achieved OR and
unplanted calls. Require 16/20 detections. Commit the full gate before
measuring any observed odds. Check the frozen gate during scoring.

## Intervals and decision

T680 supplied shuffle intervals only. Use 2,000 whole-page bootstrap
draws with replacement, Random(2711) reset per cell, on pages with
eligible tokens. Recompute the pooled ratio with each sampled page's
multiplicity. Give the central 95% by nearest ranks. Retain infinities,
omit undefined zero-over-zero draws and give their count.

Call gap if both readings are testable and both ORs exceed one with
p < .05. Call no gap if all testable readings have intervals containing
one and points below 1.5. With no testable reading call untestable.
Otherwise mixed. The per-glyph and second-glyph checks are descriptive.
