# T921 plan: do rare words burst more than common words? (#524)

Seed `Random(f'921:{label}')`. Script `scripts/t921_burst.py`. Frozen before any manuscript S is computed.

## Hypothesis
The Voynich's rare words burst across the text more than its common words do, the reverse of natural text.

## Data
ZL3b-n and IT2a-n running text in page order, A and B by page language (T865 parse, all words, labels excluded). Cut into 100-word windows, the partial last window dropped. Cell sizes: IT2a-A 11,000, IT2a-B 22,700, ZL3b-A 11,100, ZL3b-B 23,000 words.

## Statistic
Rank the types of the cell by count (ties by first appearance). For each of the top 300 types take the Fano factor of its window counts (sample variance over mean). Expectation under a shuffle of the cell's words is exact: nwin/(nwin-1) * W p (1-p)(n-W)/(n-1) / (c/nwin), with c the count, p = c/n, n the words kept. X_band = mean Fano over the band / mean expectation over the band - 1. Common band = ranks 1 to 20, rare band = ranks 101 to 300. S = X_rare - X_common. p_high = (1 + shuffles with S* >= S) / 1,001 over 1,000 shuffles of the cell's words.

## Natural reference
Bible stretches at the cell's own size (T859 stretch positions .05, .45, .85 of 19 languages = 57 per cell; the other two positions, .25 and .65, are the 38 held-out stretches). Pilot (Bible only): natural S median -.11 (A) and -.21 (B), at most 13 of 57 above 0, maximum +.125/+.117/+.129/+.122, 95th percentile about +.065 (A) and +.01 (B).

## Call per cell
* "above natural": S exceeds the largest S of the 57 reference stretches and p_high <= .0025.
* "natural-like": S is at or below the 95th percentile of the 57 reference stretches.
* "undecided" otherwise.

## Verdict
* SUPPORTED if "above natural" in B in both readings.
* REFUTED if "natural-like" in B in both readings.
* CONTROL-FAILED if any B gate or control fails.
* Otherwise UNDECIDED.
A is reported only. A's gates and controls are information and outside the verdict. No bar changes after this plan is frozen.

## Gates (1,000 copies per cell; copies deal the cell's own type counts into windows, never the manuscript's order)
A copy keeps each type's total count and every window's size. Plants: types of the band get a home span of 5 consecutive windows holding a share s of their tokens (s bisected on 8 copies, 14 steps).
| gate | copy | bar |
|---|---|---|
| 1 | shuffled copy | called above in <= 10 |
| 2 | rare-burst plant, ranks 101-300, S +.25 | called above in >= 900 |
| 3 | common-burst plant, ranks 1-20, X_common +.5 | called above in <= 100 |
| 4 | common-burst plant | called natural-like in >= 900 (the natural-like branch is reachable) |
The shuffled copy's natural-like count is information only: its S has sd about .022 against a B 95th percentile of about .01, so a text with S near 0 reads natural-like in about 65 to 70% of copies and otherwise undecided.

## Controls (Bible only)
* The 57 reference stretches per cell, each called against the largest S of the other 18 languages' reference stretches and its own 1,000 shuffles: called above in <= 6.
* The 38 held-out stretches called against the 57 reference maximum: called above in <= 6.
Pilot: 1 of 57 and 0 of 38 in all four cells.

## Determinism
`python -I` rerun of the gate and control files, byte-identical.

## Beside (no verdict)
Timm, Naibbe and Dante verse at ZL3b-B's size, S and call against the cell's natural range (300 shuffles). Not run: bands 21 to 100, windows of 50 and 200, Pliny (no parsed local text), hands (the parse has no labels).

## Caveats
Reading order across A and B pages is the cell's page order. Counts of the top 300 types only. The natural range has wide spread (S from -1.1 to +.12), so "natural-like" is any S at or below about +.01 (B) and +.065 (A).
