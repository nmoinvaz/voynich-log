# T771 plan (exploratory): does whole-word reuse follow the word physically above or the word with the same index?

Fixed before any observed reuse. Issue #374. Script `scripts/t771_reuse.py`, imports T768's loader and T769's units. Hypothesis and rule are the issue's; the details the issue leaves open are fixed here.

## Units and partners

- Units are T768's and T769's: mid-line words of a lower line whose offset partner (the word above under the lower word's first glyph, one glyph per space) and index partner (the word with the same index) differ. `repro` checks the units equal T769's in all four cells.
- Reuse: the lower word equals the partner word, or lies one glyph edit from it (substitution, insertion or deletion on glyph tokens, `ch` one glyph; T371's `lev`).
- Beside only: the words either side of the offset partner (offset -1, offset +1), on the units where both exist.

## Statistic

- Strata: page, fifth of the lower line, line parity. Exact expectation per partner: the hits of the lower words exchanged within a stratum, the sum over units of (1/n) times the count of the stratum's lower words related to that unit's partner. O/E = hits over expectation, summed over strata.
- d = O/E(offset partner) - O/E(index partner). 2,000 page bootstraps, `default_rng(771)`, 95% interval = percentiles 2.5 and 97.5.
- Calls: glance if d's interval lies above 0; index if below 0; neither if it includes 0 with both gates passed; untestable otherwise.
- Expected reuse hits under exchange, before any observed reuse (`count.json`):

| Cell | Units | Near | Mid | Far | E offset: both / exact / one edit | E index: both / exact / one edit |
|---|---:|---:|---:|---:|---|---|
| ZL3b B | 7989 | 2147 | 1246 | 4596 | 335 / 69 / 266 | 375 / 75 / 300 |
| ZL3b A | 2523 | 696 | 408 | 1419 | 97 / 17 / 81 | 130 / 29 / 100 |
| IT2a B | 7686 | 1993 | 1134 | 4559 | 326 / 66 / 260 | 364 / 72 / 292 |
| IT2a A | 2264 | 620 | 351 | 1293 | 85 / 16 / 69 | 120 / 26 / 95 |

A reuse O/E of 1.30 on the offset partner is about +100 hits in ZL3b B.

## Gates (every cell; ZL3b B decides)

- Offset plant: 20 copies. Each shuffles the lower words within strata (`default_rng(771000+i)`), then replaces a lower word by its offset partner's at rate q. q is bisected (14 steps, three exchanged bases) so offset reuse O/E is 1.30. Detected when d's interval lies above 0.
- Index plant: the same with the index partner and index reuse O/E 1.30. Detected when d's interval lies below 0 (it comes out index).
- Testable when both plants are detected in at least 16 of 20 copies. Otherwise the call is untestable.
- Also reported: 20 unplanted exchanged copies give the false-up and false-down counts, and each plant's mean d.
- Both gates are committed before any observed reuse.

## Beside (observed, after the gate commit)

- Exact repeats alone and one edit alone: same d and interval (seeds 772, 773).
- Reuse O/E by position: offset -1, offset, offset +1 and the index partner on the units where both neighbors exist, each with a page-bootstrap interval.
- T769's gap bins (near g <= 1, mid g = 2, far g >= 3; split counts above): O/E with each partner and d, strata including the bin.
- The ungated cells are reported as they stand; their call is untestable unless gated.

## Fixture

Hand-listed rows of a toy pair of lines; the one-edit builder against brute-force Levenshtein over every pair of a 140-word vocabulary; the exchange expectation against every arrangement of the lower words in two strata, for exact, one edit and both, with both partners; a hand-computed d with a point interval; plant and calibration on a synthetic Zipf text; verdict cases; the 16 threshold. Mutations `exactonly`, `noindel`, `swap`, `flip`, `thr15`, `plantswap` each fail it (logs `fixture_--mutate=*.log`).
