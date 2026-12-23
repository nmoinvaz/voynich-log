# T385a1': separator rhythm by type (post hoc, exploratory)

Controls replaced after T385a1 failed; rule posted in nmoinvaz/voynich-log#29 before this run. Types of <= 3 glyphs (letters) with >= 40 tokens. List-like: gap-1 share <= shuffle mean, gaps 2-5 share >= .40, gaps 2-5 z >= +5; 500 within-paragraph shuffles.

## ZL (planted separator `ar`)

| Text | Types tested | List-like types | Strongest type by gaps 2-5 z |
|---|---:|---|---|
| Control +: planted list, 50% of paragraphs | 13 | `ar` 1054 gaps, 2-5 share 0.93 (z +32.4), gap-1 0.03 vs 0.19 | `ar` 1054 gaps, 2-5 share 0.93 (z +32.4), gap-1 0.03 vs 0.19 |
| Power: planted list, 25% | 13 | `ar` 603 gaps, 2-5 share 0.91 (z +24.3), gap-1 0.02 vs 0.19 | `ar` 603 gaps, 2-5 share 0.91 (z +24.3), gap-1 0.02 vs 0.19 |
| Power: planted list, 10% | 13 | `ar` 274 gaps, 2-5 share 0.82 (z +13.7), gap-1 0.05 vs 0.18 | `ar` 274 gaps, 2-5 share 0.82 (z +13.7), gap-1 0.05 vs 0.18 |
| Control -: Latin Bible poured into S-B | 14 | none | `et` 487 gaps, 2-5 share 0.34 (z +1.5), gap-1 0.00 vs 0.10 |
| Control -: German Bible poured into S-B | 25 | none | `die` 100 gaps, 2-5 share 0.42 (z +3.6), gap-1 0.02 vs 0.09 |
| Control -: Apicius poured into S-B | 4 | none | `cum` 35 gaps, 2-5 share 0.20 (z -0.5), gap-1 0.00 vs 0.06 |
| Voynich S-B (recipes) | 13 | none | `chey` 43 gaps, 2-5 share 0.30 (z +2.0), gap-1 0.02 vs 0.06 |
| Exploratory: Voynich H-B | 5 | none | `chdy` 20 gaps, 2-5 share 0.30 (z +1.3), gap-1 0.15 vs 0.05 |
| Exploratory: Voynich B-B | 9 | none | `qol` 58 gaps, 2-5 share 0.26 (z +2.7), gap-1 0.09 vs 0.04 |

- Controls: positive pass; negatives pass. Power: 25% flagged, 10% flagged.

## IT2a (planted separator `ar`)

| Text | Types tested | List-like types | Strongest type by gaps 2-5 z |
|---|---:|---|---|
| Control +: planted list, 50% of paragraphs | 10 | `ar` 1192 gaps, 2-5 share 0.93 (z +32.7), gap-1 0.03 vs 0.19 | `ar` 1192 gaps, 2-5 share 0.93 (z +32.7), gap-1 0.03 vs 0.19 |
| Power: planted list, 25% | 10 | `ar` 616 gaps, 2-5 share 0.90 (z +23.6), gap-1 0.04 vs 0.19 | `ar` 616 gaps, 2-5 share 0.90 (z +23.6), gap-1 0.04 vs 0.19 |
| Power: planted list, 10% | 10 | `ar` 222 gaps, 2-5 share 0.80 (z +12.4), gap-1 0.05 vs 0.17 | `ar` 222 gaps, 2-5 share 0.80 (z +12.4), gap-1 0.05 vs 0.17 |
| Control -: Latin Bible poured into S-B | 14 | none | `et` 487 gaps, 2-5 share 0.33 (z +0.6), gap-1 0.00 vs 0.10 |
| Control -: German Bible poured into S-B | 25 | none | `die` 90 gaps, 2-5 share 0.43 (z +3.8), gap-1 0.02 vs 0.09 |
| Control -: Apicius poured into S-B | 4 | none | `cum` 39 gaps, 2-5 share 0.18 (z -0.9), gap-1 0.00 vs 0.06 |
| Voynich S-B (recipes) | 10 | none | `chey` 42 gaps, 2-5 share 0.29 (z +1.7), gap-1 0.02 vs 0.05 |
| Exploratory: Voynich H-B | 4 | none | `or` 37 gaps, 2-5 share 0.32 (z +1.6), gap-1 0.03 vs 0.07 |
| Exploratory: Voynich B-B | 8 | none | `qol` 65 gaps, 2-5 share 0.28 (z +3.1), gap-1 0.08 vs 0.04 |

- Controls: positive pass; negatives pass. Power: 25% flagged, 10% flagged.

## Verdict (exploratory)

- refuted (ZL: controls pass, list-like none; IT2a: controls pass, list-like none)
