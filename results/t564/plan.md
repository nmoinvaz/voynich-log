# T564 plan: which of the scribe's habits sets h2

Issue #180. Written and committed before any T564 text was generated. A descriptive ablation.

## Question (the scribe's process)

T535's cipher scribe has the Latin Bible, six tables and a deck of cards on the desk. He follows a chart that names the
table from the last glyph he wrote (chance q), sometimes reuses a spelling near his last words (card habit h),
sometimes runs words together (f), and at each quire revises some table entries (r). His text is less predictable glyph
by glyph than the Voynich: h2 in characters is 2.246 against 1.996 in B. Which habit, changed alone, sets that?

The evidence can go both ways: each arm may move h2 by the gap, by nothing, or away from it.

## Arms

T535's code is imported, not edited. Each arm changes one setting. Fresh seeds 790-794, sections A and B.

| Arm | Change from T535 (s 2, h .4, f .08, r .05, q .70 B / .50 A) | Factor |
|---|---|---|
| base | none | - |
| h0 | h 0 | card habit |
| f0 | f 0 | run-together words |
| s0 | deck s 0 | deck |
| s3 | deck s 3 | deck |
| q1 | q 1.0 | chart |
| r0 | r 0 | revisions |

In q1 the scribe writes with q = 1. The reader weighs the chart with q = 1 - 1e-9, because at exactly 1 a word that
left the chart has probability 0 and the reader cannot score it.

Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on). `PYTHONHASHSEED=0`, `python3 -P -s -B`.

## Controls, run first

1. T535 B seed 610 reproduced byte for byte (lines and layout). Failure: control-failed, nothing else is run.
2. The reader recovers at least 99% of the plaintext letters on every text. A text under 99% is flagged in every table.
   It is kept.

## Decision rule (issue #180)

h2 is `gates.h2` over characters, a separator between words and at line ends. V is Voynich B's (1.996). For each arm and
B seed, the share of the gap closed is (h2 base - h2 arm) / (h2 base - V), base and arm on the same seed.

- A factor is the **main source** if one of its arms closes at least 50% of the gap on at least 4 of 5 seeds, and no
  other factor does.
- Otherwise: **no single source**. If two or more factors pass, they are named.

A share over 100% (h2 falls below V) counts as closing and is flagged as an overshoot. A is reported the same way
against Voynich A (2.143) and decides nothing.

## Also reported, deciding nothing

Per arm, section and seed: h2 in characters and glyphs and the change from base on the same seed, the 12 T448 traits,
singleton share, split share, types per 10k. One SVG of the h2 change per arm.

## Abstaining

Seeds are not replaced or added. A seed with no unambiguous spelling writes no text; its cell is then not counted as
closing. Anything chosen after seeing results is labeled exploratory. A change in h2 from an arm that also loses the
reader or other traits says which habit moves h2, not that the changed scribe is a better model.
