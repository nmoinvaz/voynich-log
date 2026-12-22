# T679 · Many different words carry the seven opening pairs

**Spread.** In ZL3b the ten most frequent pairs of first words account
for 26 of 624 adjacent later-line pairs. The share falls inside the
central 95% of shuffles that keep each opening glyph class in its original
position. Even the most common ordered pair, daiin above qokaiin, occurs
only five times. The pattern seen in [T658](../t658/README.md) does not
require a small list of repeating word pairs.

[Plan](plan.md) · [Counts, controls, rankings and null distributions](tables.md)
· [Coordinator's control clarification](https://github.com/nmoinvaz/voynich-log/issues/282)

| Reading | Unique pairs | Top ten / total | Share | Central 95% under shuffle | Upper tail |
|---|---:|---:|---:|---:|---:|
| ZL3b | 594 | 26 / 624 | 4.167% | 3.365–4.808% | 0.364864 |
| IT2a | 599 | 25 / 626 | 3.994% | 3.195–4.473% | 0.341066 |
| GC2a | 567 | 30 / 601 | 4.992% | 3.494–4.992% | 0.030997 |

Both lines must follow the first line of the same paragraph. The sample
includes all seven directed class pairs, keeps overlaps and pools Currier
A and B. Shuffling exchanges words between lines of the same language,
paragraph role and opening class. It includes eligible donors outside
the counted pairs. The top ten are selected again on every draw, with
ties resolved by EVA spelling. The intervals describe the distribution
of shares under 10,000 permutations. Upper tails include ties, with
one added to both numerator and denominator.

## Positive excess

For each word pair subtract its expected count given the two donor pools.
Each eligible edge links different classes, so the expected contribution
is the product of the two relevant word frequencies. Sum the ten largest
positive differences and divide by the sum of all positive differences.
Signed differences across *all* pairs would sum to zero. This is a
secondary comparison.

| Reading | Positive types | Top ten / positive mass | Share | 99th percentile | Upper tail |
|---|---:|---:|---:|---:|---:|
| ZL3b | 591 | 20.3812 / 569.2515 | 3.580% | 4.171% | 0.260074 |
| IT2a | 596 | 19.8392 / 573.3303 | 3.460% | 4.031% | 0.290971 |
| GC2a | 565 | 24.3688 / 545.1047 | 4.471% | 4.326% | 0.003900 |

GC2a's positive excess is more concentrated than its shuffled reference.
It still lies below the registered 30% cutoff for spread. Only ZL's raw
share decides. The three readings cover the same pages and GC's EVA
mapping used ZL and IT. The test cannot exclude many distinct formulas,
word choices linked to particular pages, or other sources of the class
pattern. It does not establish why the opening glyphs recur.

## Controls before manuscript scoring

The seven original whole-paragraph counts and T658 class streams
reproduced in every reading. The deciding plant used a new word per
class across 60% of eligible edges. Shared endpoints receive a single
word. The affected count includes additional edges with both endpoints
changed through neighboring plants. Every plant was tested against
permutations of its own changed word frequencies.

| Reading | Clean formula calls | 60% formula calls | Single-pair target | Largest class count | Single-pair calls |
|---|---:|---:|---:|---:|---:|
| ZL3b | 0 / 20 | 20 / 20 | 125 | 124 | Infeasible |
| IT2a | 0 / 20 | 20 / 20 | 125 | 129 | 0 / 20 |
| GC2a | 0 / 20 | 20 / 20 | 120 | 121 | 0 / 20 |

The original single-pair sensitivity check needs more identical class
pairs than ZL provides. The largest group in each reading is o above q.
The other two readings permit the plant but do not recover it as formula.
A planted 20% concentration alone cannot reach the 50% formula threshold.
This limits sensitivity to smaller concentrations.

## Reproduction

From the worktree with NumPy, the [T442 cache](../t442/sources.md) and
the standard checkouts, run

```sh
nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t679_pairs.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t679/tables.md -
```

Invented overlapping edges and exhaustive small-pool permutations check
the shared endpoints and expectation. Direct dictionary counts check
the batched ranking. Append `--mutate=plant`, `--mutate=expected` or
`--mutate=rank` to the Python command alone for the deliberate failures.
All three mutations stopped at the intended check. A fresh run reproduced
the tables byte for byte.
