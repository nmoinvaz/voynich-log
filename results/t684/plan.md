# T684 · First-word length inside paragraphs

Freeze before new counts or scores. The [T667 tables](../t667/tables.md) already give the
secondary First contrast for **both** the panel and the Voynich readings. Those samples
included paragraph or block starts. Here we exclude them in all texts as specified in #286.

## Sample and measurement

Use the [T667 plan](../t667/plan.md) and its [T663 rules](../t663/plan.md) with the same
21 T652 manuscripts, six readings by section, units, split rules, paragraph and block
definitions, pages and exclusions. Import T667 and its T663 loaders, verify the frozen
panel and input hashes, and check the ordered T667 continuing lines and inventory.

Start from T667's continuing lines of at least four readable words. As for its First
sample, require the first word after any incoming fragment removal to be readable.
Never promote another word past an unreadable one. Omit all first lines as flagged by
T663's boundary function, including block starts and pilcrows. Record the losses.

For each text, take the population SD of all retained word lengths on this new main
sample. Hold that SD fixed. D is the first retained word length minus the mean of
all others on that line, divided by this SD. Report the equal-line mean, the exact
shuffle SD of that mean and their ratio. Reuse T663's 2,000 whole-page resamples
with replacement and linearly interpolated 95% percentile intervals, seed 663.

## Controls before observed D

Check synthetic paragraph roles, unreadable first words, split fragments, y/q exclusions,
the first-word contrast and decision boundaries. Exercise runnable mutations.
Apply T667's exact null check to sorted length multisets. A random line order within
each line has expectation zero. Verify its variance from sums and sums of squares.
Initialize Random(663) per text. Shuffle each sorted line independently 200 times
and standardize each trial's mean D by its exact shuffle SD. Require pooled absolute
mean ≤ .05, population variance from .9 to 1.1 and every absolute text mean in
standard errors ≤ 3.5. Report the full calibration.

Keep T667's shortening plants, moving the intervention to the first word. For B3,
D3, H1 and all six Voynich samples, use the first twenty shuffles and Random(1663)
per text. Shorten 30% of openers by one rounded text SD using T663's donor, rounding
and feasibility rules. Reverse the shuffled lines to use its last-position plant and
reverse back to measure. Require every trial feasible, a decrease of at least .2
and a planted upper page endpoint strictly below the unplanted mean. Stop before
observed scores on any control failure.

## Decision

Unusual if both ZL means exceed the highest manuscript mean and both lower page
endpoints exceed that manuscript's upper endpoint. Ordinary if both ZL means lie
in the closed range of manuscript means. Otherwise between. Show IT2a and GC2a
alongside. Also show each Voynich reading by section after excluding lines where
the first retained word starts with y or q, keeping the main SD. Only the full
ZL A and B comparisons decide. Graph the panel, or the controls if the gate fails.
