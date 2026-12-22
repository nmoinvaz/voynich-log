# T722 · Which boundaries carry the ending difference?

Exploratory follow-up to [T714](../t714/README.md). Freeze this plan before
any new count or score. B decides. Repeat the same analysis in A for context.

## Sample and edits

Keep T714's count-differing lines with identical readable ZL and GC glyphs.
Use T713's rejoin of every one-ZL-word to two-GC-word split. Preserve all
other boundaries and compare the results to ZL in the original line order.
On each line partition the common glyph string at every position that is
a boundary in both readings, including the ends. Each interval between
consecutive shared boundaries is one span. Count words from ZL to GC.

| ZL words | GC words | Class |
|---|---|---|
| 1 | 1 | Unchanged |
| 1 | 2 | Stop, missed rejoin |
| 2 | 1 | Merge |
| k ≥ 2 | k | Shift |
| Any other differing span | | Complex |

Record events, affected lines, pages and overlaps. For each intervention
restore ZL boundaries only within spans of the designated class, holding
the original partition fixed. Start afresh from the rejoined GC reading
for each class. A line can contain several events and classes.

## Controls before observations

Check toy lines containing all classes, a multiglyph EVA token, repeated
events and a missing rejoin. Verify membership and exact recovery of ZL,
unrelated boundaries, decision endpoints and rejection of a single nonzero
draw. Keep deliberate errors runnable.

On the fixed sample, replace every remaining differing span with ZL's cuts
by the same edit routine. Require exact recovery of each ZL line from GC and
GC minus ZL exactly zero at unit weights and on every paired page draw in
both sections. Compute each reading separately. Stop on any failure.
Commit the control output before computing any uncorrected or single-class
contrast. Reproduce T714's identical-glyph estimates at published precision
before interpreting the interventions.

## Estimates and decision

Keep T714's fixed ending categories, T369 ratio R, ten seeds, within-page
partner shuffles and the same 2,000 paired whole-page draws per section.
Recompute the near-copy exclusion, partner shuffles and R on edited words.
Report GC minus ZL before each intervention and after each class alone.
Also show the change from rejoined GC, subtracting within each draw.
Use percentile 95% intervals. An endpoint at zero counts as including zero.

A class carries B's residual by the issue rule if its restoration alone
leaves an interval containing zero and each other single-class restoration
leaves an interval strictly above zero. Otherwise call it shared or unresolved.
The test is exploratory and cannot identify which transcription is correct.
