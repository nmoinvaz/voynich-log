# T745 · Agreement on glyphs beside doubtful gaps

[Issue 348](https://github.com/nmoinvaz/voynich-log/issues/348).
Exploratory. Commit this plan before calculating pair rates. Use the full
T735 pooled sample for the decision. Show sections A and B separately
using ZL metadata.

## Gaps and classes

On the T735 frame of ZL paragraph lines use each reading's own eligible
gaps, even when the other reading has no eligible gap on the line.
Keep native commas and periods between adjacent pieces belonging to
fully readable T711 groups. Count each comma in a chain. Ignore drawing
breaks. Never bridge unreadable groups. Use the last atomic EVA glyph of
the left piece and the first of the right piece after T735's conversion.
Reproduce T735's inventory and verify each line's eligibility and flags.

| Index | Left class | Right class |
|---:|---|---|
| 0 | y | o |
| 1 | n | ch or sh |
| 2 | l | q |
| 3 | r | d |
| 4 | o | a |
| 5 | s | l or r |
| 6 | m or g | gallows k t p f ckh cth cph cfh |
| 7 | all other | all other |

The left classes separate the proposed exits y and n and most other
frequent closers. The right classes distinguish benches, gallows, q
and l/r, informed by T430 and T437. These groupings describe glyphs.
The analysis does not measure strokes.

## Comparison

For each sample include in the correlation only pairs with at least
30 eligible gaps in both readings. Rank the per-pair fractions marked
with a comma, using average ranks for ties and equal weight per pair.
Take the Pearson correlation of those ranks. Report the five highest
and lowest fractions per reader among these pairs, breaking ties by
class index on the left and then the right. Include the full pair table.

Exchange flags uniformly among all eligible gaps within each line,
independently in each reading. Keep rare pairs in the exchanges. Use
10,000 draws from Random(745) reset per comparison, ZL before GC.
Uniform integer draws from random bytes use rejection before taking
remainders to avoid bias. For a line with m marks in n gaps sample a
uniform m-element subset. Use an inclusive upper tail with one added to
both counts. Stop if fewer than two pairs qualify or the ranks are constant.

## Gate

Before examining any observed pair rates, erase original placements.
For each of 20 independent pooled copies use the fixed table above.
An even sum of left and right class indices gets weight 2, odd gets 1.
Generate independent Bernoulli marks with probability equal to the
weight times the original reader's pooled mark count divided by the sum
of weights on that reader's eligible gaps. This gives the same expected
total with an exact twofold ratio of high to low probabilities. Each copy
has new line totals. Use Random(1745) across copies and readers in order.
Keep the eligible slots fixed. Apply the same correlation and line
exchange test to each copy.

Check compound glyphs, chains, unreadable groups, drawings, tied ranks,
line-preserving exchange, inclusive tails and decision thresholds on
known examples. Retain deliberate faults. Commit the full gate before
calculating any observed pair rate. Require at least 16 of 20 p-values
strictly below .05 or stop as untestable. If passed, call glyph-driven
if pooled p < .05 and line only otherwise. These labels do not identify
a writing mechanism. Section comparisons are descriptive.
