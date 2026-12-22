# T544 plan: the scribe lifts his pen between half-word units

Issue #160. Written and committed before any T544 text was generated or scored.

## Hypothesis (the scribe's process)

The cipher scribe has the Latin Bible, six tables and a deck of cards on the desk, as in T539. He spells one plaintext
unit at a time: a whole word for one letter, or a prefix half and a suffix half for two letters. What changes is where
he lifts the pen. After a whole-word unit he leaves a space with chance p_w, after a prefix half with chance p_h, and
after a suffix half with chance p_w. Without a space he writes the next half onto the word under his pen.

## The scribe, exactly

- The script is T539's (T535 with f 0): spelling, table choice by the glyph just written, card habit and quire
  revisions are unchanged. The two letters of a pair are still spelled together, then written half by half.
- The pen is a separate random stream (`pen <seed>`), so p_w 1, p_h 0 leaves every other draw alone.
- A line has its skeleton's word count in written words. A unit is never split across lines: a suffix after a lifted
  pen stays on its line, even as one word over the count. A space-less end keeps the line open, as T535's fusion does.
- The width check is made on the whole unit before its first half, only where a new written word starts. The width is
  multiplied by cipher words per written word, expected from p_w and p_h (1 exactly at p_w 1, p_h 0).
- The card habit looks at the last five cipher words (whole units), as in T535.
- No cap on units per written word. The share of written words with four or more half-units is reported.
- Where the prefix and suffix meet inside one glyph token, the pen cannot lift there. Counted and reported.

## The reader

T504's `read_line` allows several whole cipher words in one written word (its fusion handling), but not a space
between a prefix and its suffix: it reads token by token, and a half alone has no reading. So it does not cover p_h.

The new reader takes the line as one glyph string with the written spaces marked, and does not know which spaces the
scribe dropped. It segments the string into cipher words. A cipher word may hold at most one space, only at its
prefix-suffix meeting point. Priors: a space after a cipher word p_w (no space 1 - p_w), at the meeting point p_h
(1 - p_h); the line end is certain. Tables, chart, deck shares, modifier and Latin model are T504's and T512's.
If a line has no reading, it is read again allowing single glyphs to be skipped at a heavy cost.
Accuracy is the share of plaintext letters recovered, compared line by line.

## Can the evidence go both ways?

Yes. Lifting the pen inside a pair and dropping it between cipher words changes split share, singletons, types, the
T529 ratio and the regular-join share by amounts not known before the run. The reader may also fail.

This is not a blind design. Every earlier part of the scribe was chosen after its own runs were seen, on the same
plaintext and target. Only the pen rule and seeds 660-664 are new.

## Settings

r2, m .25, fixed card order, s 2, edge-keeping strict quire revisions r .05, card habit h .4, f 0, q .70 (B) and .50
(A). Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.
`PYTHONHASHSEED=0`, `python3 -P -s -B`.

## Controls, run first

1. p_w 1, p_h 0 reproduces `results/t539/B_seed630` (lines and layout) byte for byte.
2. T518's three controls of the slot-regular classifier pass.
3. T529's irregular/regular ratio on the Voynich reproduces .95 (A) and 1.09 (B).
4. T541's adjacent-pair regular-join share on the Voynich reproduces 8.2% (A) and 6.8% (B).
5. The new reader recovers at least 99% of the letters of the control text.
6. On every text no spelling is shared between letters on any table and no entry has a changed edge.
7. The reader recovers at least 99% of the letters on every verdict text.

T529's ratio and the regular-join share are also computed on the control text.
A failure of 1-6, or of 7: control-failed, verdict texts not scored against the Voynich.

## Fit and verdict (issue #160)

Grid p_w in {.85, .7} x p_h in {.1, .2}, B, seeds 480-482. Chosen: median split share closest to Voynich B (41.2%),
among cells whose three readings are all at 99% or more; tie to the larger p_w, then the smaller p_h. A is not used.

Verdict seeds 660-664, A and B, at the chosen cell. All figures are medians of five seeds, each section against its
own Voynich value.

- **favored**: in both sections split share within 25% of the Voynich (relative), singletons within 10% (relative),
  T529 ratio in 0.8-1.3, adjacent-pair regular-join share within 25% (relative); and median T448 misses B at most 1,
  A at most 2.
- **refuted**: no grid cell gives median B split share within 50% of the Voynich (relative) with the reader at 99% or
  more. As the issue words it, this includes the case where no cell reaches 99% at all; no verdict texts are then made.
- **undecided** otherwise.

## Also reported, deciding nothing

The 12 traits per seed, `gates.py` singletons, h2 and edge, split share, T529 ratio, regular-join share, types per
10k, reader accuracy, half-units per written word. Every scored text is saved.

## Abstaining

Seeds are not replaced or added. A seed with no unambiguous spelling writes no text: control-failed. T529's ratio
abstains where a class has under 30 one-off words. Anything chosen after seeing results is labeled exploratory.
