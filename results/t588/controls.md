## T588 controls

Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.

1. T581 B seed 910 (x .5, p_h .025): lines byte-identical, layout byte-identical; reader 99.2935%, recorded 99.2935%; shared 0, edges changed 0, over limit 0 (pass).

2. Voynich halves. A trait differs when half 2 is outside the harness band around half 1. Whole-section values agree with T581's: yes.

### Section A

| Trait | Whole | Half 1 | Half 2 | Band around half 1 | Differs |
|---|---:|---:|---:|---:|---|
| Edge MI excess | +0.119 | +0.118 | +0.121 | 0.030 |  |
| R (edge / within-word) | 0.08 | 0.08 | 0.08 | 0.021 |  |
| Line reset (across / within) | 0.00 | -0.07 | -0.10 | 0.150 |  |
| Word-pair MI excess | +0.060 | +0.063 | +0.070 | 0.016 |  |
| Near-repeat excess | +24.9% | +23.5% | +27.1% | 0.059 |  |
| Types with a one-edit neighbor | 99.9% | 99.5% | 100.0% | 0.249 |  |
| Halves MI / entropy | +0.189 | +0.180 | +0.158 | 0.045 |  |
| Vocabulary drift (rho, p) | +0.27, p 0.005 | +0.29, p 0.005 | +0.14, p 0.109 | drifts or not | yes |
| Types per 10k tokens | 2,966 | 3,175 | 3,862 | 794 |  |
| End lock MF | 0.775 | 0.776 | 0.769 | 0.194 |  |
| Word-length CV (signs) | 0.390 | 0.391 | 0.386 | 0.098 |  |
| Last-sign share R_last | 0.491 | 0.478 | 0.503 | 0.120 |  |
| Edge excess (gates) | +0.138 | +0.139 | +0.146 | - | |
| Singletons | 68.8% | 69.1% | 72.4% | - | |
| Split share | 33.2% | 26.7% | 25.9% | - | |
| h2 chars | 2.143 | 2.134 | 2.117 | - | |
| h2 glyphs | 2.324 | 2.309 | 2.304 | - | |
| Words | 11,194 | 7,776 | 3,418 | - | |

Section A: 1 of 12 traits differ (drift); the other direction (half 1 around half 2) gives 1.

### Section B

| Trait | Whole | Half 1 | Half 2 | Band around half 1 | Differs |
|---|---:|---:|---:|---:|---|
| Edge MI excess | +0.225 | +0.236 | +0.223 | 0.059 |  |
| R (edge / within-word) | 0.14 | 0.13 | 0.14 | 0.033 |  |
| Line reset (across / within) | 0.01 | 0.04 | -0.06 | 0.150 |  |
| Word-pair MI excess | +0.082 | +0.122 | +0.063 | 0.031 | yes |
| Near-repeat excess | +29.4% | +20.9% | +35.7% | 0.052 | yes |
| Types with a one-edit neighbor | 99.7% | 99.8% | 100.0% | 0.250 |  |
| Halves MI / entropy | +0.259 | +0.268 | +0.230 | 0.067 |  |
| Vocabulary drift (rho, p) | +0.25, p 0.005 | +0.31, p 0.005 | +0.21, p 0.005 | drifts or not |  |
| Types per 10k tokens | 2,307 | 2,218 | 2,916 | 554 | yes |
| End lock MF | 0.814 | 0.830 | 0.790 | 0.207 |  |
| Word-length CV (signs) | 0.354 | 0.355 | 0.352 | 0.089 |  |
| Last-sign share R_last | 0.615 | 0.665 | 0.580 | 0.166 |  |
| Edge excess (gates) | +0.250 | +0.277 | +0.240 | - | |
| Singletons | 67.9% | 67.3% | 68.5% | - | |
| Split share | 41.2% | 32.9% | 31.9% | - | |
| h2 chars | 1.996 | 1.878 | 2.036 | - | |
| h2 glyphs | 2.090 | 1.951 | 2.138 | - | |
| Words | 22,996 | 8,689 | 14,307 | - | |

Section B: 3 of 12 traits differ (wordmi, near, types); the other direction (half 1 around half 2) gives 2.

Halves agree (fewer than 3 traits differ in each section): FAIL.

3. Reader 99.2935% against the 98.5% bar (pass).

Controls pass: False.
