Part 1: page size check (pass rule unchanged)

| Survivor | Page | Lag 1 | Lag 2 | Mean 3-10 |
|---|---:|---:|---:|---:|
| Voynich A | 200 | 1.21 | 1.31 | 1.24 |
| Voynich B | 200 | 1.17 | 1.50 | 1.23 |
| melody note | 200 | 1.34 | 1.90 | 1.26 |
| melody neume | 200 | 2.42 | 2.02 | 1.38 |
| melody syllable | 200 | 2.36 | 2.02 | 1.37 |
| melody sung word | 200 | 2.16 | 1.82 | 1.47 |
| Hindi lists chunk 3 | 200 | 1.30 | 1.12 | 1.17 |
| Voynich A | 300 | 1.25 | 1.38 | 1.28 |
| Voynich B | 300 | 1.24 | 1.57 | 1.29 |
| melody note | 300 | 1.40 | 1.99 | 1.33 |
| melody neume | 300 | 2.57 | 2.15 | 1.47 |
| melody syllable | 300 | 2.50 | 2.14 | 1.46 |
| melody sung word | 300 | 2.32 | 1.96 | 1.59 |
| Hindi lists chunk 3 | 300 | 1.38 | 1.22 | 1.27 |
| Voynich A | 500 | 1.28 | 1.42 | 1.35 |
| Voynich B | 500 | 1.29 | 1.65 | 1.34 |
| melody note | 500 | 1.48 | 2.10 | 1.40 |
| melody neume | 500 | 2.75 | 2.30 | 1.56 |
| melody syllable | 500 | 2.66 | 2.28 | 1.55 |
| melody sung word | 500 | 2.50 | 2.11 | 1.70 |
| Hindi lists chunk 3 | 500 | 1.62 | 1.43 | 1.47 |

Part 2 (exploratory): sample check, melody sung word, 600,000 units each

| Sample | Lag 1 | Lag 2 | Mean 3-10 |
|---|---:|---:|---:|
| first sources | 2.32 | 1.96 | 1.59 |
| last sources | 2.26 | 1.90 | 1.61 |
| random chants | 2.76 | 2.26 | 1.66 |

Part 2 (exploratory): key-free fingerprints

| Text | Words | Length mean | Length sd | Symbols | Symbol bits | Next-symbol bits | Place info share | Top-10 word share |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Voynich A | 11,232 | 4.11 | 1.62 | 29 | 3.88 | 2.28 | 18.8% | 16.3% |
| Voynich B | 23,039 | 4.60 | 1.64 | 30 | 3.84 | 2.03 | 19.9% | 14.7% |
| Chant, glyph = note, word = sung syllable | 150,000 | 1.99 | 1.89 | 19 | 3.17 | 1.79 | 1.0% | 59.8% |
| Chant, glyph = note, word = sung word | 60,000 | 4.84 | 3.82 | 19 | 3.17 | 1.99 | 0.6% | 17.1% |
| Latin Bible, glyph = letter | 35,000 | 5.32 | 2.61 | 25 | 4.01 | 3.22 | 4.7% | 18.0% |
