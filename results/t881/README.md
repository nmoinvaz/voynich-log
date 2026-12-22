# T881: do touching words have a preferred order once their edge glyphs are fixed?

**Supported**, by the filed rule. Pairs of words keep one order more often than in copies that
exchange words with the same first and last glyph on the same page (p .001 in ZL and IT2a). A placebo
that takes the right word from half a page away does not. The preference does not show when the
exchange also matches the second glyph from each end, so it may sit in the words' edges and not in
the words.

![t881](t881.svg)

## Verdict

S is 0 for no preference and 1 when every pair keeps one order. P lines, Currier A and B, each line's
first and last word dropped.

| | ZL | IT2a |
|---|---:|---:|
| pairs touching twice or more | 1,887 | 1,789 |
| adjacencies in them | 6,091 | 5,705 |
| S | .057 | .048 |
| S over exchanged copies | .013 | .011 |
| S minus that | +.044 | +.037 |
| adjacent p | .001 | .001 |
| placebo p | .77 | .31 |

The size is about that of a 70/30 order planted on every pair, and about 15% of Latin's in the same
page layout.

## Controls (committed before the score)

| Arm, on shuffled word order | Passes if p <= .01 in | ZL | IT2a |
|---|---|---:|---:|
| shuffled, no order | at most 2 of 40 | 0 | 0 |
| planted 75/25 | at least 18 of 20 | 20 | 20 |
| planted 70/30 (not gated) | | 20 | 20 |

| Fixture, in the page layout | ZL adjacent p | ZL placebo p | IT2a adjacent p | IT2a placebo p |
|---|---:|---:|---:|---:|
| Latin | .001 | .87 | .001 | .40 |
| Naibbe ciphertext | .001 | .29 | .001 | .77 |

## Side numbers, no verdict

| Part | ZL S minus copies | ZL p | IT2a S minus copies | IT2a p |
|---|---:|---:|---:|---:|
| Currier A | +.023 | .089 | +.022 | .149 |
| Currier B | +.047 | .001 | +.039 | .001 |
| pairs one glyph edit apart | +.048 | .004 | +.031 | .040 |
| all other pairs | +.043 | .001 | +.037 | .001 |
| exchange matched on two glyphs at each end | -.006 | .66 | -.004 | .53 |

Caruana, Layfield and Abela's skewed pairs, |k - (n - k)| > 5, as a share of all touching pairs:

| | Manuscript | Exchanged copies | p |
|---|---:|---:|---:|
| ZL | .0030 (54 pairs) | .0020 (37) | .001 |
| IT2a | .0023 (41 pairs) | .0017 (31) | .013 |

The paper found about double against a whole-book shuffle. Against this null the excess is smaller.
This count uses touching pairs, not their three-word window, sections or stop-word cut.

## What the two-glyph exchange can see (added after the score)

It changes a slot's word in 21% of draws, against 57 to 58% for the rule's exchange. To see what it
can still find, word orders were planted as in the gate and scored with it, 20 sets each:

| Plant | ZL S minus copies | ZL found | IT2a S minus copies | IT2a found |
|---|---:|---:|---:|---:|
| 75/25 | +.039 | 20 | +.048 | 20 |
| 70/30 | +.023 | 18 | +.029 | 19 |
| manuscript | -.006 | | -.004 | |

So an order of words spread evenly over pairs would mostly have shown. One held by the commonest
words would not, because this exchange seldom moves them.

Splitting the pairs does not settle which it is. Only 59 (ZL) and 60 (IT2a) pairs have both words
change in at least half the draws, and they show no preference even under the rule's exchange
(p .42 and .41). A looser split, on whether any other word shares a slot's cell, counted 97 to 99% of
pairs as movable and was replaced.

## Limits

- An order of two-glyph edges, rather than of words, is not ruled out.
- An order is not syntax. A copy-and-edit habit could make one. One-edit pairs show it, and so do the
  rest.
- There is no self-citation comparator.
- Currier A alone is not shown. It has a quarter of the pairs.
- The filed rule does not say whether p reads T or S. The plan fixed T before any score.

## What ran

`scripts/t881_run.sh fixture|gate|score|after`, exit 0 each. All four were rerun with and without
`-I`, byte-identical.

- `after` recounts T and S for the manuscript from the pages in plain Python. Both match.
- The first fixture run stopped on a wrong expected value in the parse check (`daiin` is five glyphs,
  not four). It wrote nothing.
