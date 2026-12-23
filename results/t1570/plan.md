# T1570 plan: recount of T101 and T102 (written before any count)

## Read before writing this
results/t101_104.md, results/t095_100.md, results/t054.md, the T054, T096, T099, T101 and T102 rows,
and F048, F092, F093, F095 to F099 (the last grep also showed F092, F095, F097, not needed).
The issue body and dl/cantus README, log and table heads. A listing of results/.
The first 600 bytes of results/mx_chants.json were printed (two chant records); it is not used.
scripts/t1570_explore.py counted chants per source and tried a few filters to find the stated
1,659 chants. None gives exactly 1,659.

compare8's eight measures are named (column heads) but not defined in any permitted report, and
neither is the agreement rule. They are taken from the reviewed code after the blind pass.

## Blind pass: parse steps
- Chants: rows of chant.csv with a volpiano and a full_text_manuscript; 1,659 of them drawn with
  random.Random(1), kept in file order.
- Notes: volpiano characters 8 9 a-h j-s A-H J-S, uppercase folded to lowercase, in the order
  89abcdefghjklmnopqrs. Accidentals, clefs, bars and other marks are dropped.
- Word unit: a group between runs of three or more hyphens. Neume unit: between any hyphen runs.
- Pitch coding: the note. Interval coding: scale steps from the previous note of the chant,
  clipped to -4..4; the chant's first note has no symbol; empty units are dropped.
- Voynich: ZL3b, all loci, language from $L; comments removed, {..} deleted, first reading of
  [..:..], words split at . and , ; words with a character outside a-z dropped. Symbols are EVA
  letters with ch, sh, cth, ckh, cph, cfh as one glyph.

## Blind pass: measures
1. pair order: over unordered pairs of different adjacent symbols in a unit, sum of the larger
   order count over sum of both.
2. place info: I(symbol; first, middle, last, only) / H(symbol).
3. two-way pairs: share of those adjacent pairs' occurrences in unordered pairs whose rarer order
   has at least 10%.
4. next-symbol bits: H(next | current), inside units.
5. symbols per unit: mean.
6. top-5 share: share of symbol tokens in the five commonest symbols.
7. next word repeats: rate of unit = previous unit, over the mean of 20 within-chant (Voynich:
   within-page) shuffles.
8. next word one-off: same for edit distance exactly 1.
- agreement: value inside the Voynich A to B range widened by 15% at each end.
- within MI: I(a; b) of adjacent symbols inside units. Edge excess: I(last; first) of consecutive
  units in a chant minus its mean over 20 shuffles of unit order. R = edge / within.
- near-variant excess: share of units with an edit-1 unit among the previous 10 of the same chant
  (Voynich: page), minus the mean over 5 within-chant shuffles.

## Verdict rows (deciding)
Every number in the T101/T102 section of results/t101_104.md: the two Voynich rows and four chant
rows of the first table with their 8 measures and scores, the four rows of the second table, and
+2.8/+3.1 for the Voynich near-variant excess; the numbers in F098 and F099; and the gates:
T101 refuted if compare8 <= 4/8 or R >= 0.28; T102 "not" if all interval excesses <= +0.5%.

## Tolerances
- Values with no random draw (measures 1 to 6, within MI, scores, gates): equal at the printed
  precision. Scores and gate outcomes must be equal.
- Draw-based values (measures 7 and 8, edge excess, R, near-variant excess): |logged - own| <=
  4 sqrt(2) SD + half the last printed digit, where SD is the standard deviation of my value over
  20 reseedings at the draw count the reviewed code ran (both SEs taken as SD). In the blind pass
  the draw counts are those above. Where a share sits at 0 or 1 or at the floor, the pooled SE of
  the issue's rule is used.
- A value that depends on set or dict order is run at PYTHONHASHSEED 0 to 4 and judged by the spread.
- Judged under the reviewed code's conventions, and under the brace-deleting loader if that is what
  the logged values need; the committed loader's values are then reported beside them.

## Call
supported if every deciding value matches and the gates and call follow; refuted if one fails, with
the case; undecided if a check cannot run.
