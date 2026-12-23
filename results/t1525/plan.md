# T1525: plan, written before any count

Target: results/t065.md and F060. Read before counting: results/t065.md,
t064.md, t054.md, the T065, T064 and T054 rows, F060, and the quoted
docstring of the T065, T064 and T054 scripts (one or two lines each, giving
only name, measure and arguments). No script body was opened.

## Parse (blind first pass, most natural reading)

1. dl/ivtff/ZL3b-n.txt. A page header gives the hand ($H) and language ($L).
   Pages with $H 1 to 5 are used. T065's row reads "( in ZL)", a lost "$H".
2. All loci of every type, in file order, each locus one line.
3. Remove <!...> comments. <-> and <~> break a word. Remove other tags.
   [a:b] takes a. Braces are dropped and their letters kept. Apostrophes are
   removed. Words split at "." and ",". A word holding anything but a-z after
   this is dropped.
4. Glyphs: cth, ckh, cph, cfh, ch and sh are one glyph each, otherwise one
   EVA letter.
5. A hand's words are all kept words of its pages.

## Measures

- Edge MI: mutual information in bits between the last glyph of a word and the
  first glyph of the next word on the same line, pooled over the hand.
- Excess: real value minus the mean over shuffles of words within each page
  (line lengths kept).
- Neighbor-relative (T054): share of all tokens with an earlier word at glyph
  edit distance 1 at most 10 words back in the hand's word stream, which runs
  across pages. Excess is real minus the mean over within-page shuffles.
- Own draws: 200. random.Random seeded per hand. T065's row says 5 draws.

## Tolerances and deciding rows

- Word counts of hands 1 to 5: exact. Deciding.
- Ten excess values (two per hand): 4*sqrt(SE_target^2 + SE_own^2) plus half
  the last printed digit (0.0005 bits; 0.05 points). SE = sd/sqrt(n), sd being
  the spread of single shuffles in the own run, n_target the draw count the
  target's code ran (5 until read), n_own 200. Deciding.
- The call: no hand's value under 30% of another's, both hands >= 2,000 words,
  for either measure, so text-wide (refuted). Deciding.
- F060's ranges and "every hand shows" follow from the ten values; checked at
  their printed digits, not deciding. So are the page counts, the language
  column and the doubling from hand 1 to hands 2 and 3.

## Verdict

supported if every deciding value matches and the call follows; refuted if one
fails, with the case; undecided if a check cannot run.

Where a step above is unstated in the target, it is judged under the reviewed
code's convention once the blind pass is committed, and listed in
unstated.csv. If the logged values need the loader as it ran when logged
(letters inside {...} deleted), that loader judges and the committed loader's
values are reported beside it.
