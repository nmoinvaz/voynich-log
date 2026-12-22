# T950 · Takahashi release fidelity

Frozen for [#553](https://github.com/nmoinvaz/voynich-log/issues/553).
The archive's voynich_20261028/data/000_README.txt entry for VT0e-n
attributes the differences from IT2a-n to unreadable characters. Test
whether the letters agree on every fully readable running line. T442a
measured word agreement only where the releases gave equal word counts.

## Census

Use T442's unchanged reader on both cached dl/ivtff files. Use all
numeric page and line keys it returns for P loci, including every
subtype. Reject duplicate keys before matching. Pair by page and line
number alone. Never move a record to improve agreement.

Keep native tokens. T442 takes the first alternative, keeps brace
contents, removes comments and tags, and treats dots, commas and both
drawing gaps as token breaks. Concatenate the units of each token and
then the tokens without separators. Both streams must match
`[a-zA-Z]+` in full before lowercasing. Compare the resulting letters
at every shared eligible key, even if the token counts differ.

On equal plain streams compare the sets of cumulative token lengths,
excluding the end. Record offsets unique to each reading. A change
in separator kind alone leaves those cuts unchanged. Inventory missing,
empty and nonplain records. For IT with one or more question marks and
only ASCII letters otherwise against plain VT, try one letter per mark
first. Then allow zero or one letter independently per mark, preserving
every other letter in order and matching the whole line. List any
residual keys as unresolved. These checks are descriptive.

## Decision and controls

Any gate miss is control-failed. Any plain letter difference refutes
the claim. With none, coverage of at least 95% of the 4,118 shared keys
supports it. Lower coverage with no difference is undecided. This is a
fixed census. There is no power estimate or inference about accuracy
or independence.

Before splitting real differences, check both SHA-256 values against
[T442's manifest](../t442/sources.md), every published inventory field
and shared unique P keys. Reproduce T442a at its published precision.

| Shared keys | Token count agreement | Equal-count tokens | Word agreement |
|---:|---:|---:|---:|
| 4,118 | .999 | 34,423 | .998 |

Check each file against itself. Plant synthetic case and space changes,
drawing gaps, alternatives, unknowns, high codes, an equal-count cut
move, an unequal-count letter edit, missing and duplicate keys and
cutoff cases. A dropped letter in an identity pair must fail. Commit
the passing gate before the census. Publish keys and counts without
copying the source text.
