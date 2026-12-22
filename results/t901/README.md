# T901: is the touching-word order in the words or in two glyphs at each edge?

**Undecided**, by the filed rule. T881 took the expected order of a pair from one glyph on each side
of the gap. Taking it from two, an order is left over in ZL3b (p .001) but IT2a misses the bar
(p .012, bar .01). The placebo is quiet in both.

![t901](t901.svg)

## Verdict

S is 0 when every pair's two orders come out as its edges predict. P lines, Currier A and B, each
line's first and last word dropped.

| | ZL | IT2a |
|---|---:|---:|
| pairs touching twice or more | 1,887 | 1,789 |
| adjacencies in them | 6,091 | 5,705 |
| S | .042 | .037 |
| S over exchanged copies | .026 | .022 |
| S minus that | +.016 | +.015 |
| adjacent p, supported at .01 or less | .001 | .012 |
| placebo p | .75 | .31 |

IT2a has 11 of 999 copies at or above the real value. The bar allows 9. Refuted needed p over .05
and is not close.

## How much of T881's excess is left

Same copies, both statistics. This reading is not part of the rule.

| Text | ZL keeps | IT2a keeps |
|---|---:|---:|
| manuscript | 38% | 41% |
| Latin in the layout | 107% | 111% |
| Naibbe ciphertext in the layout | 98% | 100% |
| planted 70/30 word order* | 97% | 99% |
| planted edge-only order | -1% | 8% |

*Against T881's committed plant of the same rule, on other draws.

Where the order is by word, the two-glyph table keeps nearly all of it. In the manuscript most of
T881's excess goes with the second glyph at each edge. What is left is under half the size of a
70/30 order planted on every pair.

## Gate (committed before the score)

Found means p <= .01.

| Arm, on shuffled word order | Passes if | ZL | IT2a |
|---|---|---:|---:|
| shuffled, no order | at most 2 of 40 | 0 | 0 |
| word order 70/30 | at least 32 of 40 | 36 | 38 |
| common-word order 75/25 | at least 32 of 40 | 38 | 37 |
| edge-only order | at most 6 of 40 | 0 | 2 |
| edge-only order, T881's statistic | at least 32 of 40 | 40 | 40 |

| Fixture, in the page layout | ZL adjacent p | ZL placebo p | IT2a adjacent p | IT2a placebo p |
|---|---:|---:|---:|---:|
| Latin | .001 | .073 | .001 | .71 |
| Naibbe ciphertext | .001 | .43 | .001 | .77 |

## Side numbers, no verdict

S minus its copies under the rule's statistic.

| Part | ZL | ZL p | IT2a | IT2a p |
|---|---:|---:|---:|---:|
| Currier A | +.016 | .14 | +.031 | .082 |
| Currier B | +.017 | .006 | +.014 | .025 |
| pairs one glyph edit apart | +.029 | .035 | +.011 | .15 |
| all other pairs | +.014 | .007 | +.016 | .017 |
| both words among the 50 commonest | +.014 | .013 | +.013 | .029 |
| all other pairs | +.026 | .032 | +.024 | .066 |

No part carries the leftover order alone.

## Limits

- The gate shows the test works from a 70/30 order up. The pilot found a 60/40 order in only 8 to 11
  of 100 sets, so IT2a's miss says little against a weak order.
- The test is not exact against edges. An edge-only order read as a word order in 4 to 7 of 100
  pilot sets.
- One frequent word ordered against a whole class of partners reads as an edge order when that word
  is most of its own two-glyph class.
- Edges of three glyphs are not tested.
- An order is not syntax.

## What ran

`scripts/t901_run.sh gate|score`, one process at `nice -n 10`. The plan and script are `b8e68ae3`,
the gate `751817ed`, the score `350d90fd`. The score recounts T and S in plain Python.
`scripts/t901_graph.py` draws the figure and prints the share table.

Both steps rerun byte for byte, with and without `-I`.
