# T1402 rerun, footnotes kept

Chapters 834, words 169889.

## T094: are label words concentrated like names?

Share of word types found on >= 2 pages (chapters), by count in the running text.

| Text | Count band | Label types | On >= 2 pages | Other types | On >= 2 pages |
|---|---|---:|---:|---:|---:|
| Dioscorides, chapter titles as labels (control) | 1 | 70 | 0.0% | 17,694 | 0.0% |
| Dioscorides, chapter titles as labels (control) | 2-3 | 178 | 59.0% | 6,595 | 71.2% |
| Dioscorides, chapter titles as labels (control) | 4-9 | 295 | 83.4% | 3,132 | 96.5% |
| Dioscorides, chapter titles as labels (control) | 10+ | 128 | 99.2% | 1,751 | 100.0% |
| Voynich | 1 | 63 | 0.0% | 4,680 | 0.0% |
| Voynich | 2-3 | 70 | 98.6% | 1,074 | 98.4% |
| Voynich | 4-9 | 74 | 100.0% | 530 | 100.0% |
| Voynich | 10+ | 140 | 100.0% | 348 | 100.0% |

Bands where labels are >= 10 points lower: control 2, Voynich 0. Control FAILS.


## T153

| Text | Title words | Odd at title | Odd elsewhere | Hapax at title | Hapax elsewhere | p (odd enriched) |
|---|---:|---:|---:|---:|---:|---:|
| Dioscorides (control) | 834 | 6.0% | 5.0% | 8.4% | 10.5% | 0.11 |

## T154

| Text | Pages | Title word recurs on its page |
|---|---:|---:|
| Dioscorides (control) | 834 | 60.2% |

## T177: do words cluster by topic across pages?

| Text | Pages | Types >= 20 tokens | Median pages found / expected |
|---|---:|---:|---:|
| Voynich A | 114 | 89 | 0.90 |
| Voynich B | 82 | 192 | 0.87 |
| Latin Bible | 352 | 411 | 0.82 |
| Dioscorides | 352 | 280 | 0.89 |
| Timm generator | 63 | 82 | 0.78 |
| Naibbe cipher | 204 | 177 | 1.01 |

## T179: types with a one-edit neighbor

| Text | Types (>= 2 tokens) | With a neighbor |
|---|---:|---:|
| Voynich A | 913 | 99.9% |
| Voynich B | 721 | 99.7% |
| Latin | 1,049 | 58.6% |
| Italian | 822 | 57.7% |
| Dioscorides (Greek) | 1,249 | 62.2% |
| Timm generator | 962 | 97.3% |
| Naibbe cipher | 1,173 | 99.2% |


## T199: is a paragraph's second word an epithet?

| Text | Second words | One-off share | Other mid-line words | One-off share |
|---|---:|---:|---:|---:|
| Dioscorides (control) | 834 | 5.8% | 168,221 | 10.5% |
| Voynich A | 233 | 27.0% | 7,843 | 15.9% |
| Voynich B | 475 | 20.6% | 17,585 | 10.9% |


Dioscorides words: 169889, B stretch: 109889

## T215: model 4 tuning (edge and near repeats only)

| Plaintext | k | Layout | beta | gamma | Edge | Near repeats |
|---|---:|---|---:|---:|---:|---:|
| Dioscorides (Greek) | 1 | A | 2 | 3 | +0.140 | +18.8% |
| Dioscorides (Greek) | 1 | B | 3 | 0 | +0.239 | +24.0% |
| Dioscorides (Greek) | 3 | A | 1.5 | 0 | +0.138 | +1.9% |
| Dioscorides (Greek) | 3 | B | 2 | 0 | +0.224 | +14.4% |

## T215: model 4, layout A

| Trait | Voynich A | Dioscorides k=1 | Dioscorides k=3 |
|---|---:|---:|---:|
| Edge MI excess | +0.119 | +0.140 ✓ | +0.138 ✓ |
| R (edge / within-word) | 0.08 | 0.11 ✗ | 0.12 ✗ |
| Line reset (across / within) | -0.00 | 0.08 ✓ | -0.03 ✓ |
| Word-pair MI excess | +0.060 | +0.063 ✓ | +0.017 ✗ |
| Near-repeat excess | +25.1% | +20.3% ✓ | +8.0% ✗ |
| Types with a one-edit neighbor | 99.9% | 89.3% ✓ | 77.9% ✓ |
| Halves MI / entropy | +0.189 | +0.155 ✓ | +0.109 ✗ |
| Vocabulary drift (rho, p) | +0.27, p 0.005 | +0.23, p 0.005 ✓ | +0.15, p 0.005 ✓ |
| Types per 10k tokens | 2,966 | 4,311 ✗ | 5,088 ✗ |
| Line-start same first glyph (ratio) (layout) | 0.39 | 0.95 ✗ | 0.97 ✗ |
| First-line word gain (glyphs) (layout) | +0.272 | -0.072 ✗ | +0.097 ✗ |
| Line-final shortening (layout) | -3.1% | -1.9% ✓ | -1.1% ✓ |
| Last-line fill (layout) | 0.66 | 0.64 ✓ | 0.69 ✓ |
| Core traits missed | - | 2 | 5 |

## T215: model 4, layout B

| Trait | Voynich B | Dioscorides k=1 | Dioscorides k=3 |
|---|---:|---:|---:|
| Edge MI excess | +0.225 | +0.239 ✓ | +0.224 ✓ |
| R (edge / within-word) | 0.14 | 0.18 ✗ | 0.17 ✓ |
| Line reset (across / within) | 0.01 | 0.02 ✓ | 0.02 ✓ |
| Word-pair MI excess | +0.081 | +0.101 ✗ | +0.042 ✗ |
| Near-repeat excess | +29.6% | +22.7% ✓ | +14.6% ✗ |
| Types with a one-edit neighbor | 99.7% | 88.2% ✓ | 80.1% ✓ |
| Halves MI / entropy | +0.259 | +0.189 ✗ | +0.157 ✗ |
| Vocabulary drift (rho, p) | +0.25, p 0.005 | -0.01, p 0.721 ✗ | -0.03, p 0.841 ✗ |
| Types per 10k tokens | 2,307 | 4,264 ✗ | 5,119 ✗ |
| Line-start same first glyph (ratio) (layout) | 0.58 | 1.04 ✗ | 1.01 ✗ |
| First-line word gain (glyphs) (layout) | +0.383 | -0.025 ✗ | -0.026 ✗ |
| Line-final shortening (layout) | +6.9% | -3.8% ✗ | -1.7% ✗ |
| Last-line fill (layout) | 0.63 | 0.58 ✓ | 0.58 ✓ |
| Core traits missed | - | 5 | 5 |

## T215: untuned core traits missed (of 7)

| Plaintext | k | A | B | Matches all 7 in both |
|---|---:|---:|---:|---|
| Dioscorides (Greek) | 1 | 2 (R, types) | 5 (R, wordmi, halves, drift, types) | no |
| Dioscorides (Greek) | 3 | 4 (R, wordmi, halves, types) | 4 (wordmi, halves, drift, types) | no |

## T226

| Cipher | Greek Dioscorides | Its own null spread |
|---|---:|---:|
| Control: model 4 coding Pliny 20-27 | +0.085 | 0.012 |
| Control: model 4 coding Italian Bible | +0.304 | 0.003 |
| Control: no-plaintext twin | -0.060 | 0.011 |
| Voynich B stems | +0.018 | 0.008 |
| Voynich B cores | +0.049 | 0.002 |
| Voynich A stems | +0.023 | 0.025 |

Cipher words: 22996. Dioscorides words: 169889; N stretch 22996.

Normalizers (gain on own coded stretch): Greek Dioscorides +0.151

## T228

| Cipher | Greek Dioscorides |
|---|---:|
| Control: coded Pliny (want Latin) | 0.48 |
| Control: coded Italian (want Italian) | 1.84 |
| Control: coded German (want German) | 1.18 |
| Voynich B stems | 0.07 |
| Voynich B cores | 0.31 |
| Voynich A stems | 0.23 |

