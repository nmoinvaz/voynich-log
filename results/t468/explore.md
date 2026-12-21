## T468 exploratory: litany and name-list passages alone

Chosen after the verdict; the pick rule is in plan.md.

| Text | Words | Share of the text |
|---|---:|---:|
| Grimoire | 3,220 | 13.4% |
| Agrippa | 6,549 | 5.2% |

### Layout A (✓ = within the band around Voynich A)

| Trait | Voynich | Grimoire litanies plain | Grimoire litanies heavy | Agrippa litanies plain | Agrippa litanies heavy |
|---|---:|---:|---:|---:|---:|
| Edge MI excess | +0.119 | +0.089 ✓ | +0.147 ✓ | +0.025 ✗ | +0.038 ✗ |
| R (edge / within-word) | 0.08 | 0.12 ✗ | 0.17 ✗ | 0.04 ✗ | 0.05 ✗ |
| Line reset (across / within) | 0.00 | 0.69 ✗ | 0.33 ✗ | 0.71 ✗ | -0.08 ✓ |
| Word-pair MI excess | +0.060 | +0.373 ✗ | +0.369 ✗ | +0.026 ✗ | +0.025 ✗ |
| Near-repeat excess | +24.9% | +72.5% ✗ | +75.7% ✗ | -40.9% ✗ | -10.7% ✗ |
| Types with a one-edit neighbor | 99.9% | 35.9% ✗ | 43.2% ✗ | 56.2% ✗ | 62.3% ✗ |
| Halves MI / entropy | +0.189 | +0.141 ✗ | +0.141 ✗ | +0.077 ✗ | +0.068 ✗ |
| Vocabulary drift (rho, p) | +0.27, p 0.005 | +0.22, p 0.040 ✗ | +0.22, p 0.040 ✗ | -0.03, p 0.682 ✗ | -0.03, p 0.677 ✗ |
| Types per 10k tokens | 2,966 | 5,220 ✗ | 5,198 ✗ | 6,289 ✗ | 6,251 ✗ |
| End lock MF | 0.775 | 0.274 ✗ | 0.402 ✗ | 0.289 ✗ | 0.473 ✗ |
| Word-length CV (signs) | 0.390 | 0.416 ✓ | 0.336 ✓ | 0.449 ✓ | 0.376 ✓ |
| Last-sign share R_last | 0.491 | 0.771 ✗ | 0.649 ✗ | 0.734 ✗ | 0.618 ✗ |
| Traits missed (of 12) | - | 10 | 10 | 11 | 10 |
| Word tokens in the layout | - | 3,155 | 3,155 | 6,543 | 6,543 |

### Layout B (✓ = within the band around Voynich B)

| Trait | Voynich | Grimoire litanies plain | Grimoire litanies heavy | Agrippa litanies plain | Agrippa litanies heavy |
|---|---:|---:|---:|---:|---:|
| Edge MI excess | +0.225 | +0.095 ✗ | +0.165 ✗ | +0.028 ✗ | +0.041 ✗ |
| R (edge / within-word) | 0.14 | 0.13 ✓ | 0.20 ✗ | 0.04 ✗ | 0.06 ✗ |
| Line reset (across / within) | 0.01 | 1.63 ✗ | 2.11 ✗ | -0.72 ✗ | 0.76 ✗ |
| Word-pair MI excess | +0.082 | +0.391 ✗ | +0.394 ✗ | +0.023 ✗ | +0.027 ✗ |
| Near-repeat excess | +29.4% | +62.9% ✗ | +79.0% ✗ | -27.0% ✗ | +2.2% ✗ |
| Types with a one-edit neighbor | 99.7% | 36.3% ✗ | 43.5% ✗ | 56.3% ✗ | 62.4% ✗ |
| Halves MI / entropy | +0.259 | +0.139 ✗ | +0.140 ✗ | +0.077 ✗ | +0.068 ✗ |
| Vocabulary drift (rho, p) | +0.25, p 0.005 | +0.33, p 0.005 ✓ | +0.33, p 0.005 ✓ | +0.08, p 0.090 ✗ | +0.08, p 0.085 ✗ |
| Types per 10k tokens | 2,307 | 5,234 ✗ | 5,212 ✗ | 6,286 ✗ | 6,248 ✗ |
| End lock MF | 0.814 | 0.274 ✗ | 0.403 ✗ | 0.289 ✗ | 0.473 ✗ |
| Word-length CV (signs) | 0.354 | 0.418 ✓ | 0.337 ✓ | 0.449 ✗ | 0.376 ✓ |
| Last-sign share R_last | 0.615 | 0.770 ✗ | 0.645 ✓ | 0.734 ✓ | 0.618 ✓ |
| Traits missed (of 12) | - | 9 | 9 | 11 | 10 |
| Word tokens in the layout | - | 3,208 | 3,208 | 6,508 | 6,508 |

### Gates, h2 and junction

| Layout | Text | Edge MI (Voynich) | Singletons (Voynich) | Edge gate | Singleton gate | h2 (Voynich EVA) | Junction z | Same-glyph O/E |
|---|---|---:|---:|---|---|---:|---:|---:|
| A | Voynich | - | - | - | - | - | 56.5 | 0.56 |
| A | Grimoire litanies plain | 0.050 (0.135) | 0.668 (0.714) | fail | pass | 3.41 (2.09) | 6.1 | 1.01 |
| A | Grimoire litanies heavy | 0.090 (0.135) | 0.664 (0.714) | fail | pass | 3.80 (2.09) | 7.0 | 0.84 |
| A | Agrippa litanies plain | 0.026 (0.133) | 0.821 (0.692) | fail | pass | 3.41 (2.07) | 6.7 | 0.90 |
| A | Agrippa litanies heavy | 0.031 (0.133) | 0.816 (0.692) | fail | pass | 3.89 (2.07) | 6.0 | 0.82 |
| B | Voynich | - | - | - | - | - | 197.4 | 0.64 |
| B | Grimoire litanies plain | 0.050 (0.217) | 0.672 (0.720) | fail | pass | 3.41 (2.10) | 5.9 | 1.03 |
| B | Grimoire litanies heavy | 0.100 (0.217) | 0.667 (0.720) | fail | pass | 3.80 (2.10) | 8.3 | 0.95 |
| B | Agrippa litanies plain | 0.017 (0.232) | 0.821 (0.695) | fail | pass | 3.41 (1.98) | 4.8 | 0.91 |
| B | Agrippa litanies heavy | 0.025 (0.232) | 0.816 (0.695) | fail | pass | 3.89 (1.98) | 4.6 | 0.82 |

### Word repeats at lag 1 and 2 (observed / shuffled, 300-word pages)

| Text | Version | Lag 1 | Lag 2 |
|---|---|---:|---:|
| Voynich A | eva | 1.25 | 1.38 |
| Voynich B | eva | 1.24 | 1.57 |
| Grimoire litanies | plain | 2.15 | 2.12 |
| Grimoire litanies | heavy | 2.20 | 2.11 |
| Agrippa litanies | plain | 0.13 | 1.47 |
| Agrippa litanies | heavy | 0.13 | 1.46 |

