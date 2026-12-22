# T640 controls

## 1. T606's Voynich column through T606's own `voynich()`

47 of 47 stored values equal; differing: none.

T632's ZL3b line-start counts (open / total) through T632's `expected`:

| Section | Glyph | T632 | Here | Equal |
|---|---|---|---|---|
| A | y | 231/704 | 231/704 | yes |
| A | t | 132/342 | 132/342 | yes |
| A | ch | 79/2143 | 79/2143 | yes |
| B | y | 355/972 | 355/972 | yes |
| B | t | 244/595 | 244/595 | yes |
| B | ch | 60/3370 | 60/3370 | yes |

## 2. T595's stored pair through the same scorers

| Trait | Section | T606 model median | Here, median of 5 | Seeds equal to T606's run |
|---|---|---:|---:|---|
| echo peak | A | -0.011 | -0.011 | 5/5 |
| same-opening O/E | A | 1.07 | 1.07 | 5/5 |
| opening MI z | A | -0.3 | -0.3 | 5/5 |
| same word twice O/E | A | 0.61 | 0.61 | 5/5 |
| y-words opening a line | A | 7.3% | 7.3% | 5/5 |
| sh lead-in difference | A | -0.06 | -0.06 | 5/5 |
| split share at 1,000 words | A | 2.1% | 2.1% | 5/5 |
| split share at 4,000 words | A | 7.4% | 7.4% | 5/5 |
| split share at 8,000 words | A | 11.6% | 11.6% | 5/5 |
| partner excess | A | -1.12 | -1.12 | 5/5 |
| echo peak | B | +0.010 | +0.010 | 5/5 |
| same-opening O/E | B | 1.01 | 1.01 | 5/5 |
| opening MI z | B | -0.3 | -0.3 | 5/5 |
| same word twice O/E | B | 0.67 | 0.67 | 5/5 |
| y-words opening a line | B | 5.3% | 5.3% | 5/5 |
| sh lead-in difference | B | -0.01 | -0.01 | 5/5 |
| split share at 1,000 words | B | 2.4% | 2.4% | 5/5 |
| split share at 4,000 words | B | 7.2% | 7.2% | 5/5 |
| split share at 8,000 words | B | 17.8% | 17.8% | 5/5 |
| partner excess | B | -0.58 | -0.58 | 5/5 |

Control 2: pass.

## 3. Lines shuffled within page (3 shuffles per text; median)

| Text | Section | Echo peak, shuffled | Opening MI z, shuffled | Same-opening O/E, shuffled | Peak < .028 and MI z < 2 |
|---|---|---:|---:|---:|---|
| Timm | A | +0.011 | 0.8 | 0.98 | yes |
| Timm | B | -0.000 | 0.6 | 1.03 | yes |
| T289 | A | -0.014 | 0.3 | 1.00 | yes |
| T289 | B | -0.011 | 0.4 | 0.99 | yes |
| T595 | A | +0.020 | 0.2 | 1.00 | yes |
| T595 | B | +0.004 | -0.5 | 1.00 | yes |

Control 3 (the two generators): pass.

## 4. Generator wrapper and layout

- `fab` on the B layout of T289's loader, seed 21, equals `Scribe.eva(21)`: True.
- B layout: 82 pages, 22996 words in T289's loader; 82 pages, 22996 words in the page-aligned layout used here.
- The `commun` loader is a stand-in (plan.md addendum): the Voynich B row of `results/t289.md` is near, not equal. T303's stored numbers are not reproduced.
- T289 layout words: A 11194, B 22996.

Controls 1-4 pass: True.
