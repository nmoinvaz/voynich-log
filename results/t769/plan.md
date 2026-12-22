# T769 plan (exploratory): is the vertical echo strongest where the word above starts squarely above?

Fixed before any observed d. Issue #372. Script `scripts/t769_gap.py`, imports T768's code (`scripts/t768_echo.py`).

## Units and gap

- Units are T768's: mid-line words of a lower line whose offset partner (the word above under the lower word's first glyph, with one glyph per space) and index partner (the word at the same index) differ. `repro` checks that the units equal T768's in all four cells.
- g = the lower word's start offset minus the offset partner's start offset, in glyphs with one per space. g >= 0.
- Near g <= 1. Mid g = 2 (left out of d). Far g >= 3. Cuts fixed now.
- Split counts, before the gate (`count.json`, only geometry, no echo rate read):

| Cell | Units | Near | Mid | Far | Mean partner length near / mid / far |
|---|---:|---:|---:|---:|---|
| ZL3b B | 7989 | 2147 | 1246 | 4596 | 4.66 / 4.73 / 5.79 |
| ZL3b A | 2523 | 696 | 408 | 1419 | 4.20 / 4.30 / 5.41 |
| IT2a B | 7686 | 1993 | 1134 | 4559 | 4.74 / 4.77 / 5.78 |
| IT2a A | 2264 | 620 | 351 | 1293 | 4.30 / 4.31 / 5.44 |

Far partners run about one glyph longer, as the coordinator expected.

## Statistic

- Echo = the lower word's first glyph equals the offset partner's first glyph.
- Strata: page, fifth of the lower line, line parity, g bin (near, mid, far). Exact expectation within a stratum = sum over glyphs of n_up(g) n_low(g) / n.
- O/E(bin) = observed hits over expected hits, summed over the bin's strata.
- d = O/E(near) - O/E(far). 2,000 page bootstraps, `default_rng(769)`, 95% interval = percentiles 2.5 and 97.5.
- Calls: glance if d's interval lies above 0; flat if it includes 0 and the gate passed; reversed if below 0; untestable if the gate finds fewer than 16 of 20.

## Gate (ZL3b B decides; the other cells are reported)

- 20 copies per plant. Each copy shuffles the lower first glyphs within strata (`default_rng(769000+i)`), then replaces a lower glyph by its offset partner's at rate q.
- Strong plant: q applies only where g <= 1. q is bisected (14 steps, three exchanged bases) so the total offset O/E over all units is 1.10.
- A copy is detected when d's interval lies above 0. Testable when at least 16 of 20 are detected.
- Beside the gate: a flat plant (q for every g, total 1.10) must be called in at most 2 of 20; a weak plant (far at half the near rate, total 1.10) is reported; 20 unplanted exchanged copies give the false-up and false-down counts.
- The gate runs before any observed d. Its JSON is committed first.

## Beside (observed, after the gate commit)

- Whole-word repeats removed: units where the lower word equals the offset partner's whole word drop out of the hits, and the expectation drops those pairs exactly.
- Length matched (coordinator's addition): strata add the partner's glyph length (1 to 8+). Far units are reweighted to the near units' length mix, per length class present in both. Reported next to the main d with a 2,000-page bootstrap (`default_rng(789)`).
- O/E by single gap g = 0 to 6+.
- IT2a B beside. A cells beside if gated.

## Fixture

Toy lines with hand-listed gaps and bins, a hand-counted tally, brute-force word-excluded expectation, a hand-computed length-matched d, a point interval from equal pages, plant shapes, calibration, verdict cases and the 16 threshold. Mutations `cut`, `cuts`, `plantflat`, `sign`, `space`, `nolen`, `words` each fail it (logs `fixture_--mutate=*.log`).
