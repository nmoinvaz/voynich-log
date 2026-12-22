# T974 plan: does the Voynich rank-frequency curve bend as natural ones do? (#577)

Seed `Random(f'974:{label}')`. Script `scripts/t974_zipfshape.py`. Frozen before any manuscript C is computed.

## Hypothesis
The Voynich rank-frequency curve bends between its head (ranks 1 to 10) and its body (ranks 11 to 300) differently from natural texts of the same size. Two-sided; supported means the manuscript's C lies outside what natural texts show.

## Data
ZL3b-n and IT2a-n running text, A and B by page language, P lines, plain a-z words (same parse as T848; bracket alternatives read as the first choice, drawing marks and labels excluded). Cells and page counts: tokens IT2a-A 10,534, IT2a-B 22,584, ZL3b-A 10,672, ZL3b-B 22,782. B decides; A is information only.

## Statistic
Word types sorted by count over the whole cell (ties by type order). slope(a,b) = least-squares slope of log frequency on log rank over ranks a to b. C = slope(11,300) - slope(1,10). C < 0: head flatter than body.

## Natural range
Min to max of C over natural texts cut to the cell's token count N: one stretch of N tokens starting at floor(.45 x (length - N)) of each text; a text shorter than N drops out. Texts: 19 Bibles (`dl/bible/*.xml`), Pliny (`phi0978.phi001.perseus-lat2.xml`), every T652 medieval witness (24 keys; only those with at least N tokens stay: 8 at B size, H1 H11 H12 H13 H3 H4 H5 H7). Tokens: XML tags stripped, lowercased, runs of letters; medieval words are the reader's tokens lowercased. Hashes: `natural_hashes.txt` (19 Bibles and Pliny), `medieval_hashes.txt` (202 files, equal to `results/t652/SHA256SUMS`). Natural C per text is in `natural_<cell>.csv`, computed before any manuscript C. Texts per cell: IT2a-A 32, IT2a-B 28, ZL3b-A 31, ZL3b-B 28. Natural range: IT2a-B -0.6825 to +0.1928, ZL3b-B -0.6846 to +0.1962.
The range is wide, so supported needs a large effect. The head ranks depend on function words and orthography, so natural texts differ widely there.

## Interval
1,000 page-block bootstrap draws of the cell (pages resampled with replacement, C recomputed), 95% band (2.5th to 97.5th percentile). Natural texts are cut into consecutive blocks of the cell's mean page size and bootstrapped the same way. A call per text or cell:
* below natural: band upper end < natural min.
* above natural: band lower end > natural max.
* natural-like: point inside the natural min to max.
* undecided otherwise.

## Verdict (B decides)
* CONTROL-FAILED if any B gate or the determinism check fails.
* SUPPORTED if the band lies wholly outside the natural range in the same direction in both B readings.
* REFUTED if the point is inside the range in both readings.
* Otherwise UNDECIDED (including a band that straddles the range edge).
A's gates are information. A failed gate ends the arm as control-failed; the manuscript C may then be scored descriptively, outside the verdict. No bar changes after this plan is frozen.

## Gates (B cells; 1,000 copies per cell; each copy is a plant or shuffle of one natural text of the cell's size, cycling through the texts, called against that text's leave-one-text-out range)
| gate | copy | bar |
|---|---|---|
| 1 | natural texts, bootstrapped, called below or above the others' range | <= 2 of N |
| 2 | word-shuffled natural texts called outside | <= 2 of N |
| 3 | head-flattened plant called below natural | >= 827 of 1,000 |
| 4 | the same plant called natural-like | <= 100 |
| 5 | head-steepened plant called above natural | >= 900 |
| 6 | the same plant called natural-like | <= 100 |
| 7 | `-I` rerun of natural and gate files byte-identical | all |

Plants: flatten = ranks 1 to 10 reweighted by (r/10)^1 (a thinned head token becomes a token of the same block drawn from ranks above 10) and ranks 11 to 300 reweighted by (300/r)^.25 (extra tokens overwrite tokens beyond rank 300). Steepen = ranks 1 to 10 reweighted by (r/10)^-1 (extra head tokens overwrite tokens beyond rank 10). Length and blocks stay. A word shuffle leaves the type counts, so gate 2 tests the page-block bootstrap against the natural range only.

## Deviations, set before any manuscript C
* A sorted head cannot flatten past s_head = 0, so C >= s_body for a flattened head; the filed head-flattened gate of 900 of 1,000 is out of reach (natural-only dry runs: best plants 61 to 84%; Arabic, Croatian, Czech, Hebrew and Polish bases never reach the lower edge). The flatten plant also steepens the body (g = .25), which the filed rule did not name.
* Flatten bar: pooled k = 854 of 1,000 (866 IT2a-B, 842 ZL3b-B) from the natural-only dry run; bar = floor(k - 2.33 sqrt(k (1 - k/1000))) = 827 (about 1% chance of a chance failure). Fresh-seed check (tag `fresh:`): 869 and 836, both at or above 827. Coordinator ruling.
* The flat-head side has weaker power, about the pooled k/1000 = .85; the steep-head side detects 1,000 of 1,000.

## Beside (no verdict)
A cells; ranks 1 to 5 as the head; the glyph-level curve (glyph types, ranks 6 to 20 minus 1 to 5, against natural texts at the glyph level); types merged to cores (first and last glyph stripped).
