# T635 · The adjacent opening pattern replicates in part

Both readings show a link between consecutive line openings inside paragraphs even
when the two initial glyphs differ. Every directed pair chosen in T586 occurs over
1.3 times as often as expected in IT2a. The joint verdict is **partial** because
the gallows-pair ratio in Currier B exceeds the fixed cutoff of 0.7. The same
restriction to pairs within paragraphs gives a similar result in ZL.

| Section | Reading | Unequal-initial MI z | Gallows O/E | Directed ratios above 1.3 |
|---|---|---:|---:|---:|
| A | ZL3b | 7.46 | 0.446 | 10/10 |
| A | IT2a | 8.15 | 0.495 | 10/10 |
| B | ZL3b | 12.22 | 1.070 | 10/10 |
| B | IT2a | 11.81 | 1.063 | 10/10 |

[Plan](plan.md) · [Directed pairs, reverse ratios and counts](t635.md)

## Where the ZL shortage occurs

A [post hoc check](diagnostic-plan.md) separates the original all-line result into
pairs that stay in one paragraph and pairs that cross into a new paragraph on the
same page. In B the entire shortfall occurs at paragraph boundaries. Inside B
paragraphs the observed count slightly exceeds expectation. In A both groups
contribute to the shortfall.

| ZL gallows pairs | Observed | Analytic expectation |
|---|---:|---:|
| A within | 10 | 22.44 |
| A across | 5 | 26.94 |
| B within | 52 | 48.60 |
| B across | 31 | 101.50 |

[All totals](boundaries.md). Subtraction and direct enumeration agree. Both use
the same T586 lines and gallows definition. The shuffle keeps the paragraph role
of the lower line but can put any other line above it. In the manuscript a paragraph
start usually follows a paragraph end. Different opening habits at those positions
could produce the shortage without the writer avoiding a particular pair.
A test preserving both positions would address that distinction.

## Checks and limits

The original ZL pair counts, mutual information z scores, full-page gallows ratios
and directed-pair list reproduced. Count expectations use analytic adjacency
probabilities. MI is in bits. Its z values use the SD over T586's within-page
line shuffles. The synthetic page check enumerates every order. Both deliberate
errors stopped their checks. Fresh processes reproduced both reports byte for byte.

IT2a and ZL read the same pages. The selected pairs were chosen on ZL and can
reflect shared page features. The results concern transcription robustness.

From the voynich-log worktree with NumPy and standard checkout locations, run

```sh
nice -n 10 python3 -I -B scripts/t635_adjacent.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t635/t635.md -
nice -n 10 python3 -I -B scripts/t635_boundaries.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t635/boundaries.md -
```

Use `--mutate=self` on the first Python command alone or `--mutate=position` on
the second to reproduce the failures.
