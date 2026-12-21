## T439a: with the rest of the next word fixed, does the end glyph still pick the first stroke's class?

In-line pairs; X = conditional excess MI of the end glyph and the next word's first glyph given the rest R; null permutes first glyphs within (page, R). S = class share of X for T430's pen entry classes; p against 1,000 random partitions of the same sizes.

### Controls (synthetic first glyphs on ZL's real (page, end glyph, rest) triples)

| Kind | Runs with p < .01 | Runs with z_g >= 3 | Median S | Median random median | Median X / target | Pass |
|---|---:|---:|---:|---:|---:|---|
| class-led | 10/10 | 10/10 | 1.022 | 0.318 | 0.60 | yes |
| identity-led | 0/10 | 10/10 | 0.206 | 0.408 | 0.63 | yes |
| word-type | 4/10 | 0/10 | 0.000 | -0.088 | 0.00 | yes |

Controls pass. Control runs use 200 random partitions each.
