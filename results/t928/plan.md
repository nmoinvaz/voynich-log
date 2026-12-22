# T928 plan: are the common words as free on their left side as natural function words? (#531)

Seed `Random(f'928:{label}')`. Script `scripts/t928_leftnbr.py`. Frozen before any manuscript L is computed.

## Hypothesis
The Voynich has no function words. In natural text the commonest words follow almost any word and rare words follow a narrow set. Test whether the Voynich's common words are as free on their left side as natural ones.

## Data
ZL3b-n and IT2a-n running text in page order, A and B by page language (T865 parse, all words, labels excluded), as one flat sequence of adjacent word pairs. Cell sizes: IT2a-A 11,081, IT2a-B 22,797, ZL3b-A 11,194, ZL3b-B 23,002 words.

## Statistic
Rank types by count (ties by first appearance), top 300. For each, count the distinct word types that stand immediately before it. X_band = (sum over the band of observed distinct left neighbors) / (the same sum, mean of 200 shuffles of the cell's words) - 1. Common band = ranks 1 to 20, rare band = ranks 101 to 300. L = X_common - X_rare. The right-neighbor L is reported only. p_low = (1 + shuffles with L* <= L) / 1,001 over 1,000 shuffles.

## Natural reference
Bible stretches at the cell's own size, 19 languages x positions .05, .45, .85 (57 per cell); positions .25 and .65 (38) are held out. Pilot (Bible only, no manuscript number): L positive in 57 of 57 at B size, minimum +.057, 5th percentile +.088, median +.18, maximum +.42. At A size the minimum is -.03 and the 5th percentile +.01.

## Call per cell
* "below natural": L is under the smallest L of the 57 reference stretches and p_low <= .0025.
* "natural-like": L is at or above the 5th percentile of the 57.
* "undecided" otherwise. A cell whose L sits at the shuffle value (0) is undecided: the null sd of L is .008 to .009 (B), so p_low <= .0025 needs L <= about -.025.

## Verdict
* SUPPORTED if "below natural" in B in both readings.
* REFUTED if "natural-like" in B in both readings.
* CONTROL-FAILED if any B gate or control fails.
* Otherwise UNDECIDED.
A is reported only; A's gates and controls are information. No bar changes after this plan is frozen.

## Gates (1,000 copies per cell; copies are shuffles of the cell's words, never its order)
Plants: each type of a band gets a home set of 3 neighbor types (ranks 21 to 100, drawn by frequency); with chance s a token's left neighbor is swapped with a token of a home type. s is bisected on 8 copies for the target L. Plant sizes were set from a plants-only pilot, before any manuscript L.
| gate | copy | bar |
|---|---|---|
| 1 | shuffled copy called "below natural" | <= 10 |
| 2 | rare-restricted plant, L +.18 (the natural median) called "natural-like" | >= 900 |
| 3 | common-restricted plant, L -.06 (about .12 under the Bible minimum, 2.4x the p_low floor) called "below natural" | >= 900 |
| 4 | the same common-restricted plant called "natural-like" | <= 100 |
Info: shuffled copies called natural-like (not required), plant L mean and sd, home share s, null sd.

## Controls (Bible only)
| control | bar |
|---|---|
| 57 reference stretches, leave one language out, called "below natural" | <= 6 |
| 57 reference stretches called "natural-like" | >= 48 |
| 38 held-out stretches called "below natural" against the 57 | <= 6 |
| 38 held-out stretches called "natural-like" | >= 30 |
Pilot: 0 below natural in all; natural-like 53 to 54 of 57, 33 to 38 of 38 (bars set under these with slack).

## Determinism
`python -I` rerun of the gate and control files, byte-identical.

## Beside (no verdict)
Timm, Naibbe and Dante verse at ZL3b-B's size: L left and right, call against the cell's natural range (100 shuffles for the expectation, 300 for the null). Not run: bands 21 to 100, hands (the parse has no hand labels).

## Caveats
Pairs across line and page breaks are counted. Only the top 300 types are scored. The undecided region (L between about -.025 and +.09 in B) is wide by construction.
