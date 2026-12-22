# T954 · Word divisions in RF1b-er

Frozen for [#557](https://github.com/nmoinvaz/voynich-log/issues/557).
Does the composite favor joining at disputed word boundaries whichever
source supplies the break? T442a measured agreement on equal-count
lines. Here the two source directions are separate, so a preference
for one file alone cannot pass the joint rule.

## Units

Use T442's reader unchanged on the cached ZL3b-n, GC2a-n and RF1b-er
files. Take all numeric P loci that reader returns. Reject duplicate
page and line keys before matching. Count exclusions once in this order.

1. Missing in one or more files.
2. Any drawing gap (`<->` or `<~>`) in the T442 cleaned text of any
   of the three records, including at a line edge.
3. Empty record or any token outside `[a-zA-Z]+` in full after
   rendering each GC unit with T442b's frozen pooled GC table. Unmapped
   units become question marks. ZL and RF use their native text.
4. Lowercased concatenations differ between any of the three files.

T442 takes the first alternative, keeps brace contents, removes comments
and tags, and splits on dots and commas as well as drawing gaps.
Count offsets in letters from the start of the joined line. Keep
interior offsets between successive GC native units only. A GC unit
rendered as multiple letters has no internal opportunity. A site is a
cut in exactly one source, ZL or GC. A dot is definite and a comma
doubtful. RF joins if neither separator is present there. Count each
site once, including multiple sites on one line. Report the split by
source and source certainty, and list the eligibility losses.

## Rule

| Condition in order | Verdict |
|---|---|
| Any gate miss | control-failed |
| Either direction below 50 sites | untestable |
| Both directions join at least two thirds | supported |
| Neither direction reaches two thirds | refuted |
| One direction reaches two thirds | undecided |

Use exact integer comparisons. Only the two unsplit directional
fractions decide. This is a census of the selected lines. It gives
no power estimate and makes no claim of correct or independent
readings. T852 discusses stability of the GC mapping.

## Gate before splitting

Check all three source SHA-256 values and P inventories against T442.
Check the full frozen GC table against T442b's pooled values and use
flags. Reproduce the published ZL to RF1b-er baseline at its printed
precision.

| Common P keys | Equal token counts | Compared tokens | Word identity |
|---:|---:|---:|---:|
| 4,119 | .732 | 24,507 | .933 |

Plant both directions, following ZL alone, joining all, doubtful and
definite cuts, both drawing breaks, high codes, missing and duplicate
keys, an internal offset of a multi-letter GC unit, and the exact
decision thresholds. Inverting RF's decision on the all-join fixture
must fail. Commit the passing gate before splitting real sites.
