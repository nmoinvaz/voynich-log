## T716: does the paragraph's last word grow with the room left on its line?

**No verdict: both sections are untestable.** A planted difference of half the paragraph-final D was detected in 1 of
20 trials in A and 5 of 20 in B, against 16 needed. Read for description only, the registered contrast is +.026 in A
and +.165 in B, both with intervals across 0.

![T by section](t716.svg)

### Gate

| Text | Final lines | Left out | Used | Target T | Mean half-width | Detected | θ=0 mean T |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL A | 137 | 2 | 135 | +.232 | .471 | 1 of 20 | -.318 |
| ZL B | 420 | 59 | 361 | +.133 | .272 | 5 of 20 | -.135 |
| IT2a A | 158 | 6 | 152 | +.235 | .426 | 3 of 20 | -.278 |
| IT2a B | 435 | 73 | 362 | +.078 | .284 | 2 of 20 | -.177 |

"Left out" paragraphs have fewer than 2 continuing lines. Reaching 80% power would take about eight times as many
paragraphs as the book has.

### Observed, room as registered

T is mean D in the roomiest third minus the tightest third. Not decisive in any row.

| Text | D tight | D middle | D roomy | T | 95% interval | rho |
|---|---:|---:|---:|---:|---|---:|
| ZL A | +.492 | +.373 | +.518 | +.026 | -.411 to +.453 | +.002 |
| ZL B | +.118 | +.314 | +.283 | +.165 | -.087 to +.416 | +.076 |
| IT2a A | +.611 | +.460 | +.331 | -.279 | -.709 to +.160 | -.101 |
| IT2a B | +.074 | +.198 | +.173 | +.098 | -.165 to +.355 | +.054 |

ZL and IT2a give A opposite signs.

### 0 is not the neutral value

The last word is part of its line's glyph count, so a long one lowers room by itself. A word drawn with no regard to
the line gives T of -.318 in A and -.135 in B. The rule's "includes 0, under a quarter of D" would not have meant "no
dependence".

Measuring room before the last word pulls the other way. Both are in the table. "Dealt" permutes the real final words
among the final lines 2,000 times; it was added after the observed values were read.

| Text | Room measure | Observed T | Dealt mean | Dealt 2.5% to 97.5% | Deals at or above observed |
|---|---|---:|---:|---|---:|
| ZL A | registered | +.026 | -.334 | -.713 to +.086 | 4.5% |
| ZL B | registered | +.165 | -.151 | -.392 to +.072 | 0.3% |
| ZL A | before last word | +.503 | +.191 | -.186 to +.616 | 7.4% |
| ZL B | before last word | +.373 | +.164 | -.080 to +.404 | 4.5% |

The observed values sit high against a dealt word, most clearly in B. That is not evidence that the scribe chose by
room. Dealing also lets a long word overflow the margin, which no written line can, and ordinary manuscripts show a
much larger excess of the same kind.

### The 21 manuscripts

| Room measure | T, range | Intervals above 0 | Intervals below 0 |
|---|---|---:|---:|
| registered | -.73 to +.78 | 0 | 1 (H5) |
| before last word | -.23 to +2.33 | 19 | 0 |

These are not a paragraph-end comparison. Nine of the 21 have no paragraph mark inside any block, so their "final
lines" are mostly page or region ends written to full width. P1's room cuts are below -2, because its regions mix
very short and long lines.

### Controls

- The final lines equal T667's records, text by text, and ZL and IT2a give T667's paragraph-final D.
- Fixtures pass for the glyph count, both room measures, terciles, the interval and rho.
- A strong plant raises T and a reverse plant lowers it. An unweighted draw reproduces the page's mean length.
- All 364 manuscript source files match the hashes in T641 and T652.

### Files

`scripts/t716_{room,gate,observed,permute}.py`, [plan](plan.md), [gate](gate.md), [tables](tables.md),
[dealt words](permute.md), `gate.json`, `observed.json`, `permute.json`.
