## T498: the sheet of word parts mutated from its previous version at each new quire

Sheets: A: 11; B: 9. Voynich drift: A: rho +0.267, p 0.005; B: rho +0.255, p 0.005. All runs with PYTHONHASHSEED=0.

### Controls

1. Harness: Timm misses 7 in A and 4 in B: pass
2. r = 0 against T467: misses A [3, 3, 3, 4, 3] (T467 [3, 3, 3, 4, 3]), B [4, 4, 4, 4, 4] (T467 [4, 4, 4, 4, 4]); 6 of 6 saved texts byte-identical: pass
3. Legality, each word on the sheet in use (control runs): pass
4. Progressive sheets make drift, A (rho > .15 in at least 4 of 5 seeds): at r = 0.1, 0.2, 0.4: pass

### Positive control: progressive sheets, A layout

| r | Drift rho, seeds 455-459 | Median rho | Highest p |
|---:|---|---:|---:|
| 0.05 | +0.122 +0.099 +0.077 +0.082 +0.093 | +0.093 | 0.055 |
| 0.1 | +0.297 +0.150 +0.173 +0.196 +0.235 | +0.196 | 0.005 |
| 0.2 | +0.303 +0.323 +0.318 +0.230 +0.349 | +0.318 | 0.005 |
| 0.4 | +0.190 +0.197 +0.162 +0.114 +0.271 | +0.190 | 0.005 |
| 0.7 | +0.110 +0.118 +0.091 +0.078 +0.186 | +0.110 | 0.015 |
| 1.0 | +0.014 +0.043 +0.108 +0.063 +0.101 | +0.063 | 0.313 |

### Mutation text, grid on A (r = 0 is the T467 control)

| r | Drift rho, seeds 455-459 | Median rho | Highest p | Drift matched | Traits missed | Median | Mean | Distance (bands) |
|---:|---|---:|---:|---:|---|---:|---:|---:|
| 0 | +0.039 +0.001 +0.021 +0.009 -0.022 | +0.009 | 0.756 | 0 of 5 | 3 3 3 4 3 | 3 | 3.2 | 4.59 |
| 0.05 | +0.161 +0.103 +0.145 +0.117 +0.134 | +0.134 | 0.005 | 5 of 5 | 6 7 6 7 6 | 6 | 6.4 | 6.11 |
| 0.1 | +0.193 +0.125 +0.117 +0.183 +0.126 | +0.126 | 0.005 | 5 of 5 | 7 6 5 6 5 | 6 | 5.8 | 7.62 |
| 0.2 | +0.281 +0.288 +0.281 +0.227 +0.295 | +0.281 | 0.005 | 5 of 5 | 7 7 7 6 7 | 7 | 6.8 | 9.41 |
| 0.4 | +0.257 +0.208 +0.309 +0.160 +0.264 | +0.257 | 0.005 | 5 of 5 | 8 8 8 8 8 | 8 | 8.0 | 11.51 |
| 0.7 | +0.180 +0.178 +0.253 +0.166 +0.206 | +0.180 | 0.005 | 5 of 5 | 8 8 8 8 8 | 8 | 8.0 | 12.45 |
| 1.0 | +0.103 +0.143 +0.149 +0.116 +0.143 | +0.143 | 0.005 | 5 of 5 | 8 8 8 8 8 | 8 | 8.0 | 13.04 |

r values whose drift matches in A: 0.05, 0.1, 0.2, 0.4, 0.7, 1.0. Chosen: r = 0.1.

### Held-out B

| r | Drift rho, seeds 455-459 | Median rho | Highest p | Drift matched | Traits missed | Median | Mean | Distance (bands) |
|---:|---|---:|---:|---:|---|---:|---:|---:|
| 0 | +0.036 -0.006 +0.036 +0.076 -0.024 | +0.036 | 0.826 | 0 of 5 | 4 4 4 4 4 | 4 | 4.0 | 4.32 |
| 0.1 | +0.112 +0.089 +0.058 +0.150 +0.133 | +0.112 | 0.100 | 3 of 5 | 6 7 7 6 6 | 6 | 6.4 | 10.81 |

### Layout A, seed 455

| Trait | Voynich A | r = 0.1 | r = 0 (T467) | Timm |
|---|---:|---:|---:|---:|
| Edge MI excess | +0.119 | +0.153 ✗ | +0.123 ✓ | +0.018 ✗ |
| R (edge / within-word) | 0.08 | 0.13 ✗ | 0.09 ✓ | 0.01 ✗ |
| Line reset (across / within) | 0.00 | -0.04 ✓ | -0.01 ✓ | 2.29 ✗ |
| Word-pair MI excess | +0.060 | +0.045 ✗ | +0.212 ✗ | +0.056 ✓ |
| Near-repeat excess | +24.9% | +482.5% ✗ | +259.5% ✗ | +15.2% ✗ |
| Types with a one-edit neighbor | 99.9% | 98.6% ✓ | 99.8% ✓ | 97.3% ✓ |
| Halves MI / entropy | +0.189 | +0.066 ✗ | +0.152 ✓ | +0.281 ✗ |
| Vocabulary drift (rho, p) | +0.27, p 0.005 | +0.19, p 0.005 ✓ | +0.04, p 0.129 ✗ | +0.09, p 0.025 ✗ |
| Types per 10k tokens | 2,966 | 5,206 ✗ | 2,915 ✓ | 2,121 ✗ |
| End lock MF | 0.775 | 0.677 ✓ | 0.805 ✓ | 0.715 ✓ |
| Word-length CV (signs) | 0.390 | 0.415 ✓ | 0.435 ✓ | 0.327 ✓ |
| Last-sign share R_last | 0.491 | 0.249 ✗ | 0.375 ✓ | 0.515 ✓ |
| Traits missed (of 12) | - | 7 | 3 | 7 |

Times each trait is missed (of 5 seeds) at r = 0.1: Edge MI excess 3, R (edge / within-word) 5, Word-pair MI excess 1, Near-repeat excess 5, Halves MI / entropy 5, Types per 10k tokens 5, Last-sign share R_last 5.

### Layout B, seed 455 (held out)

| Trait | Voynich B | r = 0.1 | r = 0 (T467) | Timm |
|---|---:|---:|---:|---:|
| Edge MI excess | +0.225 | +0.168 ✗ | +0.182 ✓ | +0.018 ✗ |
| R (edge / within-word) | 0.14 | 0.14 ✓ | 0.12 ✓ | 0.01 ✗ |
| Line reset (across / within) | 0.01 | -0.00 ✓ | -0.02 ✓ | 1.57 ✗ |
| Word-pair MI excess | +0.082 | +0.019 ✗ | +0.173 ✗ | +0.056 ✗ |
| Near-repeat excess | +29.4% | +818.6% ✗ | +318.3% ✗ | +22.5% ✓ |
| Types with a one-edit neighbor | 99.7% | 98.8% ✓ | 99.8% ✓ | 97.3% ✓ |
| Halves MI / entropy | +0.259 | +0.094 ✗ | +0.192 ✗ | +0.281 ✓ |
| Vocabulary drift (rho, p) | +0.25, p 0.005 | +0.11, p 0.005 ✓ | +0.04, p 0.139 ✗ | +0.17, p 0.005 ✓ |
| Types per 10k tokens | 2,307 | 4,966 ✗ | 2,855 ✓ | 2,121 ✓ |
| End lock MF | 0.814 | 0.719 ✓ | 0.835 ✓ | 0.715 ✓ |
| Word-length CV (signs) | 0.354 | 0.386 ✓ | 0.393 ✓ | 0.327 ✓ |
| Last-sign share R_last | 0.615 | 0.287 ✗ | 0.531 ✓ | 0.514 ✓ |
| Traits missed (of 12) | - | 6 | 4 | 4 |

Times each trait is missed (of 5 seeds) at r = 0.1: Edge MI excess 5, Word-pair MI excess 5, Near-repeat excess 5, Halves MI / entropy 5, Vocabulary drift (rho, p) 2, Types per 10k tokens 5, Last-sign share R_last 5.

### Gates (descriptive, equal token counts, seed 455)

| Text | Tokens | Edge excess (bits) | Singleton share | h2 (bits) |
|---|---:|---:|---:|---:|
| Voynich A | 11,194 | 0.138 | 0.688 | 2.324 |
| r = 0.1 A | 11,194 | 0.205 | 0.708 | 2.731 |
| r = 0 A | 11,194 | 0.164 | 0.565 | 2.359 |
| Voynich B | 22,996 | 0.250 | 0.679 | 2.090 |
| r = 0.1 B | 22,996 | 0.217 | 0.632 | 2.616 |
| r = 0 B | 22,996 | 0.232 | 0.492 | 2.153 |

Legality, all mutation runs: True

Verdict: undecided
