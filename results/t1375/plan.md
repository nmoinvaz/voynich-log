# T1375 plan: recount of T201

Written before any count. Inputs read: issue #978, the T201 section of
results/t201_205.md, T201's row in tasks.csv and F203. No T201 script or
import opened.

## What is counted

- Text: ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt, pages with $L=A or $L=B,
  loci of type P only.
- Groups, per language:
  - S1: second word of each paragraph's first line.
  - MID: words of lines 2 on that are neither first nor last on the line.
  - S2: second word of each line 2 on.
  - F3: first-line words at position 3 on (last word included).
- Words with p or f are dropped from every group. Positions are fixed before
  the drop.
- One-off: a word type seen exactly once.
- Per group: word count, mean glyph length, raw one-off share, and the share
  reweighted to the S1 length distribution (per-length share times S1's share
  of that length; lengths the group lacks are dropped and weights rescaled).
- Gap: matched S1 share minus matched MID share, from unrounded shares.

## Parse steps (blind pass)

1. A paragraph opens at a line carrying <%> (or the first P line of a page
   when none is open) and closes at <$>.
2. <-> and <~> separate words. Other <...> tags and comments are removed.
3. [a:b] keeps the first reading.
4. {abc} keeps abc. @nnn; codes stay in the word as one glyph.
5. . and , both separate words.
6. Every non-empty token is a word, including those with ?.
7. One-off is judged over all P-locus words of the same language.
8. Glyph length: cth, ckh, cph, cfh, ch and sh count one each, every other
   character one.

## Tolerance

The issue makes every value exact. A count must be equal. A share, mean or gap
must equal the printed value after rounding to its printed digits. No value is
draw-based.

## Deciding rows

- All 32 cells of the report table: 8 rows of Words, Mean glyphs, raw share and
  matched share.
- F203: A 17.1 and 15.4, gap 1.7; B 17.6 and 10.6, gap 7.0; B F3 matched 14.6;
  B S2 matched 11.3.
- The call: gap under 3 points means display spillover. Undecided follows if
  exactly one language has a gap under 3.

Not deciding: F203's note with rare-glyph words kept as written (A gap 3.3,
19.1 against 15.8), which belongs to T785 and is compared under the committed
loader.

## Decision rule

supported: every deciding value matches and the call follows. refuted: one
deciding value fails under the reviewed code's convention, with a concrete case.
undecided: a check cannot run.

Where a step above differs from the reviewed code, the code's convention is
taken, listed in unstated.csv and judged under. If the logged values need the
loader as it ran when logged (letters inside {...} deleted), they are judged
under it and the committed loader's values are reported beside them.
