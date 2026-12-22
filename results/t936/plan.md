# T936 plan: do Voynich words repeat a glyph after a gap as often as natural words? (#539)

Seed `Random(f'936:{label}')`. Script `scripts/t936_repeat.py`. Frozen before any manuscript D is computed.

## Hypothesis
A Voynich word repeats a glyph, not in a row, less (or more) often than a natural word of the same length and glyph mix. Two-sided; no direction is set.

## Data
ZL3b-n and IT2a-n running text, A and B by page language (T865 parse, all words, labels excluded). Cell sizes: IT2a-A 11,081, IT2a-B 22,797, ZL3b-A 11,194, ZL3b-B 23,002 words. Glyphs as in T859 (`ch` and `sh` are one glyph); a word with other characters is split by character.

## Statistic
Types (distinct spellings in the cell) of 4 or more glyphs. R = share of those types in which some glyph occurs twice with at least one glyph between the two. Null: glyphs pooled and shuffled among types of the same glyph count; null mean = mean R over 20 shuffles. D = R - null mean. p_low and p_high are from 1,000 shuffles (D* = R* - the same null mean): p = (1 + shuffles at least as extreme) / 1,001. D weighted by token counts is reported only.

## Natural reference
Bible stretches at the cell's own size, 19 languages x positions .05, .45, .85 (57 per cell); positions .25 and .65 (38) are held out. Pilot (Bible only, no manuscript number), D at the four cell sizes:

| cell size | min | q05 | median | q95 | max |
|---|---|---|---|---|---|
| IT2a-A 11,081 | -.101 | -.084 | -.019 | +.032 | +.073 |
| IT2a-B 22,797 | -.089 | -.081 | -.019 | +.030 | +.070 |
| ZL3b-A 11,194 | -.100 | -.083 | -.019 | +.031 | +.071 |
| ZL3b-B 23,002 | -.090 | -.083 | -.016 | +.034 | +.068 |

The null sd of D is .006 to .007 (B). The Bible's false "outside" rate (leave one language out) is 4 to 5 of 57 per B cell, so a natural text from a language outside the reference falls outside its range about 8% of the time.

## Call per cell
* "below natural": D is under the smallest D of the 57 reference stretches and p_low <= .0025.
* "above natural": D is over the largest D of the 57 and p_high <= .0025.
* "natural-like": D is between the 5th and 95th percentile of the 57.
* "undecided" otherwise.

## Verdict
* SUPPORTED if B is "below natural" in both readings, or "above natural" in both.
* REFUTED if "natural-like" in B in both readings.
* CONTROL-FAILED if any B gate or control fails.
* Otherwise UNDECIDED.
A is reported only; A's gates and controls are information. No bar changes after this plan is frozen.

## Gates (1,000 copies per cell; copies are glyph shuffles of the cell's lexicon, never its spellings)
Plants start from a glyph-shuffled copy. Below plant: with chance s a type holding a repeat has its second copy replaced by a glyph the type lacks (drawn by glyph frequency). Above plant: with chance s a type with no repeat gets one glyph overwritten by a copy of an earlier glyph at least two places back. s is bisected on 8 copies (14 steps) for the target D. Plant sizes were set from the Bible-only reference above (minimum - .06 and maximum + .06, rounded), before any manuscript D.
| gate | copy | bar |
|---|---|---|
| 1 | shuffled copy called "below natural" or "above natural" | <= 10 |
| 2 | below plant, D -.15 (B) / -.16 (A), called "below natural" | >= 900 |
| 3 | the same plant called "natural-like" | <= 100 |
| 4 | above plant, D +.13, called "above natural" | >= 900 |
| 5 | the same plant called "natural-like" | <= 100 |
Info: shuffled copies called natural-like, plant D mean and sd, change share s, null sd and tails.
Dry run (plants only, 200 copies, B cells): all calls 200 of 200; calibrated D -.150 / +.130; shuffled D mean -.003 to 0, sd .006.

## Controls (Bible only)
| control | bar |
|---|---|
| 57 reference stretches, leave one language out, called outside natural (either side) | <= 9 |
| 57 reference stretches called "natural-like" | >= 44 |
| 38 held-out stretches called outside natural against the 57 | <= 6 |
| 38 held-out stretches called "natural-like" | >= 29 |
Pilot (B cells): outside 5 and 4 of 57, natural-like 50 and 49 of 57; held-out outside 1 and 2, natural-like 32 and 34 of 38 (bars set with slack).

## Determinism
`python -I` rerun of the gate and control files, byte-identical.

## Beside (no verdict)
Timm (20), Naibbe and Dante verse at ZL3b-B's size: D, token-weighted D, call against ZL3b-B's natural range (20 shuffles for the null mean, 1,000 for p). Not run: hands (the parse has no hand labels), other length cutoffs.

## Caveats
Types are counted over the whole cell, so a type's repeat is counted once however often it occurs. Words of 3 or fewer glyphs are excluded. The null keeps word lengths and the glyph pool but not glyph classes, so slot grammar alone can move D; the test asks whether the manuscript sits outside natural text, not why.
