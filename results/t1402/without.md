# T1402 rerun, footnotes without

Chapters 834, words 93677.

## T094: are label words concentrated like names?

Share of word types found on >= 2 pages (chapters), by count in the running text.

| Text | Count band | Label types | On >= 2 pages | Other types | On >= 2 pages |
|---|---|---:|---:|---:|---:|
| Dioscorides, chapter titles as labels (control) | 1 | 337 | 0.0% | 8,957 | 0.0% |
| Dioscorides, chapter titles as labels (control) | 2-3 | 191 | 85.3% | 3,280 | 93.5% |
| Dioscorides, chapter titles as labels (control) | 4-9 | 94 | 98.9% | 1,801 | 99.6% |
| Dioscorides, chapter titles as labels (control) | 10+ | 49 | 100.0% | 1,071 | 100.0% |
| Voynich | 1 | 63 | 0.0% | 4,680 | 0.0% |
| Voynich | 2-3 | 70 | 98.6% | 1,074 | 98.4% |
| Voynich | 4-9 | 74 | 100.0% | 530 | 100.0% |
| Voynich | 10+ | 140 | 100.0% | 348 | 100.0% |

Bands where labels are >= 10 points lower: control 0, Voynich 0. Control FAILS.


## T153

| Text | Title words | Odd at title | Odd elsewhere | Hapax at title | Hapax elsewhere | p (odd enriched) |
|---|---:|---:|---:|---:|---:|---:|
| Dioscorides (control) | 834 | 12.0% | 4.9% | 40.4% | 9.6% | 1.1e-15 |

## T154

| Text | Pages | Title word recurs on its page |
|---|---:|---:|
| Dioscorides (control) | 834 | 18.2% |

## T177: do words cluster by topic across pages?

| Text | Pages | Types >= 20 tokens | Median pages found / expected |
|---|---:|---:|---:|
| Voynich A | 114 | 89 | 0.90 |
| Voynich B | 82 | 192 | 0.87 |
| Latin Bible | 352 | 411 | 0.82 |
| Dioscorides | 352 | 314 | 0.95 |
| Timm generator | 63 | 82 | 0.78 |
| Naibbe cipher | 204 | 177 | 1.01 |

## T179: types with a one-edit neighbor

| Text | Types (>= 2 tokens) | With a neighbor |
|---|---:|---:|
| Voynich A | 913 | 99.9% |
| Voynich B | 721 | 99.7% |
| Latin | 1,049 | 58.6% |
| Italian | 822 | 57.7% |
| Dioscorides (Greek) | 1,009 | 59.2% |
| Timm generator | 962 | 97.3% |
| Naibbe cipher | 1,173 | 99.2% |


## T199: is a paragraph's second word an epithet?

| Text | Second words | One-off share | Other mid-line words | One-off share |
|---|---:|---:|---:|---:|
| Dioscorides (control) | 834 | 8.3% | 92,009 | 9.7% |
| Voynich A | 233 | 27.0% | 7,843 | 15.9% |
| Voynich B | 475 | 20.6% | 17,585 | 10.9% |


Dioscorides words: 93677, B stretch: 33677

## T215: model 4 tuning (edge and near repeats only)

| Plaintext | k | Layout | beta | gamma | Edge | Near repeats |
|---|---:|---|---:|---:|---:|---:|
| Dioscorides (Greek) | 1 | A | 2 | 27 | +0.147 | +27.7% |
| Dioscorides (Greek) | 1 | B | 3 | 27 | +0.238 | +33.9% |
| Dioscorides (Greek) | 3 | A | 1.5 | 3 | +0.132 | +39.5% |
| Dioscorides (Greek) | 3 | B | 2 | 3 | +0.234 | +37.7% |

## T215: model 4, layout A

| Trait | Voynich A | Dioscorides k=1 | Dioscorides k=3 |
|---|---:|---:|---:|
| Edge MI excess | +0.119 | +0.147 ✓ | +0.132 ✓ |
| R (edge / within-word) | 0.08 | 0.11 ✗ | 0.11 ✗ |
| Line reset (across / within) | -0.00 | 0.01 ✓ | 0.11 ✓ |
| Word-pair MI excess | +0.060 | +0.076 ✗ | +0.019 ✗ |
| Near-repeat excess | +25.1% | +23.3% ✓ | +37.2% ✗ |
| Types with a one-edit neighbor | 99.9% | 92.4% ✓ | 80.5% ✓ |
| Halves MI / entropy | +0.189 | +0.166 ✓ | +0.113 ✗ |
| Vocabulary drift (rho, p) | +0.27, p 0.005 | +0.04, p 0.179 ✗ | -0.02, p 0.751 ✗ |
| Types per 10k tokens | 2,966 | 4,100 ✗ | 4,785 ✗ |
| Line-start same first glyph (ratio) (layout) | 0.39 | 1.03 ✗ | 1.02 ✗ |
| First-line word gain (glyphs) (layout) | +0.272 | +0.027 ✗ | +0.037 ✗ |
| Line-final shortening (layout) | -3.1% | -1.3% ✓ | -1.3% ✓ |
| Last-line fill (layout) | 0.66 | 0.69 ✓ | 0.69 ✓ |
| Core traits missed | - | 4 | 6 |

## T215: model 4, layout B

| Trait | Voynich B | Dioscorides k=1 | Dioscorides k=3 |
|---|---:|---:|---:|
| Edge MI excess | +0.225 | +0.238 ✓ | +0.234 ✓ |
| R (edge / within-word) | 0.14 | 0.17 ✓ | 0.18 ✗ |
| Line reset (across / within) | 0.01 | -0.01 ✓ | 0.00 ✓ |
| Word-pair MI excess | +0.081 | +0.083 ✓ | +0.023 ✗ |
| Near-repeat excess | +29.6% | +33.0% ✓ | +34.6% ✓ |
| Types with a one-edit neighbor | 99.7% | 93.4% ✓ | 84.2% ✓ |
| Halves MI / entropy | +0.259 | +0.197 ✓ | +0.165 ✗ |
| Vocabulary drift (rho, p) | +0.25, p 0.005 | +0.09, p 0.025 ✗ | +0.02, p 0.284 ✗ |
| Types per 10k tokens | 2,307 | 4,070 ✗ | 4,775 ✗ |
| Line-start same first glyph (ratio) (layout) | 0.58 | 1.06 ✗ | 1.01 ✗ |
| First-line word gain (glyphs) (layout) | +0.383 | -0.006 ✗ | +0.043 ✗ |
| Line-final shortening (layout) | +6.9% | -2.2% ✗ | -2.7% ✗ |
| Last-line fill (layout) | 0.63 | 0.60 ✓ | 0.57 ✓ |
| Core traits missed | - | 2 | 5 |

## T215: untuned core traits missed (of 7)

| Plaintext | k | A | B | Matches all 7 in both |
|---|---:|---:|---:|---|
| Dioscorides (Greek) | 1 | 4 (R, wordmi, drift, types) | 2 (drift, types) | no |
| Dioscorides (Greek) | 3 | 5 (R, wordmi, halves, drift, types) | 5 (R, wordmi, halves, drift, types) | no |

## T226

| Cipher | Greek Dioscorides | Its own null spread |
|---|---:|---:|
| Control: model 4 coding Pliny 20-27 | +0.086 | 0.012 |
| Control: model 4 coding Italian Bible | +0.354 | 0.002 |
| Control: no-plaintext twin | -0.050 | 0.027 |
| Voynich B stems | +0.040 | 0.017 |
| Voynich B cores | +0.023 | 0.012 |
| Voynich A stems | +0.035 | 0.003 |

Cipher words: 22996. Dioscorides words: 93677; N stretch 22996.

Normalizers (gain on own coded stretch): Greek Dioscorides +0.319

## T228

| Cipher | Greek Dioscorides |
|---|---:|
| Control: coded Pliny (want Latin) | 0.22 |
| Control: coded Italian (want Italian) | 0.94 |
| Control: coded German (want German) | 0.70 |
| Voynich B stems | 0.10 |
| Voynich B cores | 0.22 |
| Voynich A stems | 0.13 |

