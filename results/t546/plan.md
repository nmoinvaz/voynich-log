# T546 plan: the scribe lifts his pen after a unit that ends in a word-final glyph

Issue #162. Written and committed before any T546 text was generated or scored.

## Hypothesis (the scribe's process)

The cipher scribe has the Latin Bible, six tables and a deck of cards on the desk, as in T544, and spells one table
entry at a time. He writes entries continuously. He looks at the glyph his pen just finished: if it is one he treats as
a word ending, he mostly lifts the pen; if not, he mostly writes straight on. Spaces then depend on the glyph before
them. That should lower edge coupling and R toward the Voynich and keep T544's split share.

## The final set

Counted from the ZL3b text before any run: Currier B words as `scorecard.structure("B")` gives them (the words every
T448 measure uses; 22,996 words). One occurrence is one EVA glyph token (`vx` tokenizer, as T448: ch, sh, cth, ckh,
cph, cfh are one glyph). A glyph is final if at least 50% of its tokens are the last glyph of their word.

| Glyph | Word-final | Tokens | Share |
|---|---:|---:|---:|
| y | 10,371 | 11,406 | 90.9% |
| n | 3,908 | 3,954 | 98.8% |
| r | 3,220 | 4,216 | 76.4% |
| l | 3,253 | 6,428 | 50.6% |
| m | 547 | 565 | 96.8% |
| g | 44 | 47 | 93.6% |
| b | 2 | 2 | 100% |
| u | 2 | 2 | 100% |

Final set: **y n r l m g b u**. All other glyphs are below 45% (s is the highest, 44.8%). l is close to the line.

## A conflict in the issue, and how it is handled

The issue sets the space chance "after a unit" by its last glyph, and also asks that p_f = p_o = 1 reproduce T539.
In T544 (#160) a unit is a half-word unit: a whole word, a prefix half or a suffix half. T539 never leaves a space
between a prefix and its suffix. So if the glyph rule also covers the meeting point, p_f = p_o = 1 splits every pair
and cannot reproduce T539, by construction. Both readings are fixed now and run in full:

- **half** (primary): the glyph rule covers every half-word unit, prefix halves included. This is T544's unit, and the
  grid mirrors T544's p_w and p_h. The control "p_f = p_o = 1 gives T539" can only be run with the meeting point held
  closed, and the control as the issue words it fails for this arm.
- **cell** (secondary): a unit is a whole table entry (one letter's word, or prefix plus suffix). The pen never lifts
  at the meeting point. The issue's two controls hold as written.

Each arm gets its own grid, choice and verdict.

## The scribe, exactly

- T544's scribe (T535 settings with f 0): spelling, table choice, card habit, quire revisions, pen stream
  (`pen <seed>`), line and width rules are unchanged. Only the chance of a space changes.
- After a written unit whose last glyph is in the final set he leaves a space with chance p_f, else p_o.
- Line width: T544 multiplies it by cipher words per written word expected from p_w and p_h. Here the expected spaces
  are summed over the first 20,000 units of the unrevised spelling stream, each at the chance its last glyph gives
  (and, in **half**, its prefix half's last glyph). This equals 1 space per unit at p_f = p_o = 1 in **cell**.
- Where the prefix and suffix meet inside one glyph token the pen cannot lift.

## Reader

T544's segmenting reader, told p_f, p_o and the final set: the chance of a space at a word end or meeting point is the
chance its last glyph gives (0 at the meeting point in **cell**). T544's `halves` and `readings` are imported; its
`place` and `decode` are copied with the chance made a function of the glyph.

## Controls, run first

1. p_f = p_o = 1, **cell**, reproduces `results/t539/B_seed630` (lines and layout) byte for byte.
2. p_f = p_o = 1 applied at the meeting point too is run and reported; it is expected to differ (see above).
3. Glyph rule off, p_w .85, p_h .1 reproduces `results/t544/{B,A}_seed660` byte for byte, and the new reader recovers
   the same share of letters as `t544.json` records.
4. T518's three classifier controls pass; T529's ratio on the Voynich is .95 (A) and 1.09 (B); T541's regular-join
   share is 8.2% (A) and 6.8% (B).
5. The reader recovers at least 99% of the letters on the control texts and on every verdict text.
6. On every text no spelling is shared between letters on any table and no entry has a changed edge.

A failure of 1, 3, 4, 5 or 6: control-failed, nothing scored for the arm concerned.

## Fit and verdict (issue #162)

Grid p_f {.95, .85} x p_o {.1, .3}, B, seeds 480-482. Chosen among cells whose three readings are all at 99% or more:
fewest median T448 misses; tie to split share closest to Voynich B (41.2%), then larger p_f, then smaller p_o. A is not
used. Verdict seeds 680-684, A and B, at the chosen cell. Medians of five, each section against its own Voynich value.

- **favored**: in both sections split share within 25% of the Voynich (relative), singletons within 10% (relative),
  the T448 edge trait in band on at least 4/5 seeds and the R trait in band on at least 4/5 seeds, and median misses
  B at most 2, A at most 3.
- **refuted**: no grid cell has median B split share within 50% of the Voynich (relative) together with the edge trait
  in band on at least 2 of its 3 fit seeds, with the reader at 99% or more.
- **undecided** otherwise.

## Can the evidence go both ways?

Yes. How often cipher units end in the final set, and what glyph-dependent spaces do to edge coupling, R, split share
and types, are not known before the run. This is not a blind design: every earlier part of the scribe was chosen after
its own runs on the same plaintext and target. Only the pen rule and seeds 680-684 are new.

## Settings

r2, m .25, fixed card order, s 2, edge-keeping strict quire revisions r .05, card habit h .4, f 0, q .70 (B) and .50
(A). Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.
`PYTHONHASHSEED=0`, `python3 -P -s -B`.

## Also reported, deciding nothing

The 12 traits per seed, `gates.py` measures, split share, singletons, T529 ratio, regular-join share, types per 10k,
edge excess, R, word-length CV, reader accuracy, share of units ending in a final glyph. Every scored text is saved:
primary verdict texts in `results/t546/`, the cell arm's in `results/t546/cell/`, grid texts in `results/t546/grid/`.

## Abstaining

Seeds are not replaced or added. A seed with no unambiguous spelling writes no text: control-failed. T529's ratio
abstains where a class has under 30 one-off words. Anything chosen after seeing results is labeled exploratory.
