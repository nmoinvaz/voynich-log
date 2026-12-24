# T1743 plan: recount of T230

Written before any count. Sources read: results/t230.md, results/t209_scorecard.md, the F230 row.

## Count

For Voynich A, Voynich B, Naibbe (A and B layout) and Timm (A and B layout):
glyph types with share >= 0.1%, h1, h2, mean word length, SD of word length, the check marks,
the number of the 5 traits missed, and token counts.

## Parse (my reading; neither t230.md nor T209 states it)

- Voynich: ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt. Paragraph loci (type P) of pages with
  $L=A or $L=B. Remove comments and <...> marks. [x:y] takes x. Braces are removed and their
  letters kept (the loader that deletes them is reported beside). Split on `.` and `,`.
  Drop words holding anything but a-z.
- Naibbe: voynich-research voynich_20261028/controls/generated/naibbe_ciphertext.txt.
- Timm: dl/timm_gen/repo/executable/generate/generated_text.txt, lines starting # skipped.
- Layout: the Naibbe or Timm token stream fills the Voynich A (or B) line lengths in order;
  only complete pages are kept.
- Glyph: cth, ckh, cph, cfh, ch, sh are one glyph each; every other letter is one glyph.
- h1: entropy of glyph shares, spaces not counted. h2: H(pair) - H(first glyph of pair),
  pairs inside words only.
- Word length in glyphs; SD is the population SD.
- Band: not stated anywhere I may read. First pass prints values only. Marks and misses are
  judged under the reviewed code's band, read after the blind pass is pushed.

## Tolerances

- Token counts, glyph types, misses: exact.
- h1, h2, mean, SD: match to the last printed digit (two decimals).
- The check marks: exact.
- No value is expected to be draw-based. If the code shows one is, it matches within
  4 sqrt(SE_target^2 + SE_own^2) plus half the last printed digit, with the draw count the code
  ran; a p or share at 0, 1 or the floor takes both SEs from the pooled value
  pbar = (hits_target + hits_own + 1)/(n_target + n_own + 2).
- Anything order-dependent is run under PYTHONHASHSEED 0 to 4 and judged by the spread.

## Deciding rows

All values in the two t230.md tables (5 traits, 3 texts, 2 layouts), their marks and miss
counts, and the F230 numbers (misses, the two lengths, the h2 pairs, core misses 7/7 and 7/5).
Core misses are T209's and are checked only against the crosses in the T209 report's non-layout
rows. Token counts decide nothing; they show whether the parse is right.

## Controls

The row's control is "same bands and wrapping as T229". The control here: the Voynich columns
and the T209 token counts must be reproduced before the Naibbe and Timm columns are trusted.

## Verdict

supported if every deciding value matches under the reviewed code's convention; refuted if one
fails, with the case; undecided if a check cannot run.
