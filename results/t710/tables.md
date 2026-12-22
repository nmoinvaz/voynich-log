# T710 tables

Verdict: **partial**.

Arm r was added after arm b was read and takes no part in the verdict. It closes at places drawn by putting
the verses' letter counts in a random order.

## Paragraph-final D per seed

| Section | Arm | 980 | 981 | 982 | 983 | 984 | Median | Bar |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| A | a, T595 | +0.050 | +0.093 | +0.154 | +0.145 | +0.067 | +0.093 | +0.23 |
| A | b, verse ends | +0.109 | +0.190 | +0.194 | +0.167 | +0.189 | +0.189 | +0.23 |
| A | r, shuffled places | +0.193 | -0.044 | +0.064 | +0.133 | +0.200 | +0.133 | +0.23 |
| B | a, T595 | -0.119 | -0.161 | -0.194 | -0.105 | -0.039 | -0.119 | +0.13 |
| B | b, verse ends | +0.030 | -0.039 | +0.026 | -0.059 | -0.038 | -0.038 | +0.13 |
| B | r, shuffled places | -0.039 | +0.001 | -0.120 | -0.035 | -0.041 | -0.039 | +0.13 |

| ZL | Paragraph-final D | 95% interval | Continuing D | First-word D |
|---|---:|---:|---:|---:|
| A | +0.465 | +0.296 to +0.634 | +0.011 | +0.181 |
| B | +0.265 | +0.158 to +0.358 | -0.245 | +0.148 |

## The 12 fitted traits

Median value over seeds, then the number of seeds in the Voynich band. Drift shows rho.

### A

| Trait | Voynich | a | n0 | b | n | Reading | r | n | Reading |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Edge MI excess | 0.119 | 0.101 | 5 | 0.093 | 5 | kept | 0.096 | 5 | kept |
| R (edge / within-word) | 0.084 | 0.069 | 4 | 0.063 | 2 | lost | 0.065 | 4 | kept |
| Line reset (across / within) | 0.005 | 0.033 | 4 | 0.122 | 5 | kept | 0.057 | 5 | kept |
| Word-pair MI excess | 0.060 | 0.066 | 5 | 0.070 | 5 | kept | 0.068 | 5 | kept |
| Near-repeat excess | 0.249 | 0.324 | 2 | 0.379 | 0 | lost | 0.360 | 1 | neither |
| Types with a one-edit neighbor | 0.999 | 0.986 | 5 | 0.988 | 5 | kept | 0.986 | 5 | kept |
| Halves MI / entropy | 0.189 | 0.237 | 2 | 0.248 | 0 | lost | 0.247 | 0 | lost |
| Vocabulary drift (rho, p) | 0.267 | 0.252 | 5 | 0.251 | 5 | kept | 0.271 | 5 | kept |
| Types per 10k tokens | 2966 | 3197 | 5 | 3108 | 5 | kept | 3138 | 5 | kept |
| End lock MF | 0.775 | 0.713 | 5 | 0.711 | 5 | kept | 0.712 | 5 | kept |
| Word-length CV (signs) | 0.390 | 0.418 | 5 | 0.415 | 5 | kept | 0.411 | 5 | kept |
| Last-sign share R_last | 0.491 | 0.585 | 5 | 0.595 | 5 | kept | 0.574 | 5 | kept |

### B

| Trait | Voynich | a | n0 | b | n | Reading | r | n | Reading |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Edge MI excess | 0.225 | 0.215 | 5 | 0.213 | 5 | kept | 0.209 | 5 | kept |
| R (edge / within-word) | 0.138 | 0.151 | 5 | 0.152 | 5 | kept | 0.149 | 5 | kept |
| Line reset (across / within) | 0.014 | 0.014 | 5 | 0.029 | 5 | kept | 0.023 | 5 | kept |
| Word-pair MI excess | 0.082 | 0.107 | 2 | 0.105 | 2 | kept | 0.100 | 3 | kept |
| Near-repeat excess | 0.294 | 0.284 | 5 | 0.289 | 5 | kept | 0.321 | 5 | kept |
| Types with a one-edit neighbor | 0.997 | 0.985 | 5 | 0.986 | 5 | kept | 0.987 | 5 | kept |
| Halves MI / entropy | 0.259 | 0.337 | 1 | 0.352 | 0 | neither | 0.353 | 0 | neither |
| Vocabulary drift (rho, p) | 0.255 | 0.302 | 5 | 0.268 | 5 | kept | 0.303 | 4 | kept |
| Types per 10k tokens | 2307 | 2482 | 5 | 2498 | 5 | kept | 2477 | 5 | kept |
| End lock MF | 0.814 | 0.728 | 5 | 0.727 | 5 | kept | 0.726 | 5 | kept |
| Word-length CV (signs) | 0.354 | 0.368 | 5 | 0.366 | 5 | kept | 0.367 | 5 | kept |
| Last-sign share R_last | 0.615 | 0.538 | 5 | 0.533 | 5 | kept | 0.536 | 5 | kept |

## Every text

| Section | Arm | Seed | Paragraph-final D | 95% interval | Continuing D | First-word D | Recovered | Sound | Paragraphs | Words | Lines |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | a, T595 | 980 | +0.050 | -0.103 to +0.209 | +0.251 | -0.162 | 99.26% | yes | 234 | 11194 | 1649 |
| A | a, T595 | 981 | +0.093 | -0.086 to +0.257 | +0.213 | -0.101 | 99.28% | yes | 234 | 11194 | 1625 |
| A | a, T595 | 982 | +0.154 | -0.016 to +0.342 | +0.280 | -0.188 | 99.35% | yes | 234 | 11194 | 1644 |
| A | a, T595 | 983 | +0.145 | -0.045 to +0.327 | +0.226 | -0.192 | 99.38% | yes | 234 | 11194 | 1640 |
| A | a, T595 | 984 | +0.067 | -0.122 to +0.243 | +0.281 | -0.199 | 99.39% | yes | 234 | 11194 | 1639 |
| A | b, verse ends | 980 | +0.109 | -0.090 to +0.318 | +0.311 | -0.195 | 99.43% | yes | 234 | 13655 | 1992 |
| A | b, verse ends | 981 | +0.190 | +0.006 to +0.379 | +0.247 | -0.189 | 99.38% | yes | 234 | 14027 | 2034 |
| A | b, verse ends | 982 | +0.194 | +0.021 to +0.379 | +0.296 | -0.194 | 99.26% | yes | 234 | 13635 | 1995 |
| A | b, verse ends | 983 | +0.167 | -0.001 to +0.346 | +0.160 | -0.153 | 99.24% | yes | 234 | 13770 | 2030 |
| A | b, verse ends | 984 | +0.189 | +0.002 to +0.384 | +0.139 | -0.190 | 99.21% | yes | 234 | 13952 | 2027 |
| A | r, shuffled places | 980 | +0.193 | +0.012 to +0.386 | +0.308 | -0.179 | 99.30% | yes | 234 | 14140 | 2039 |
| A | r, shuffled places | 981 | -0.044 | -0.215 to +0.134 | +0.284 | -0.172 | 99.32% | yes | 234 | 14056 | 2032 |
| A | r, shuffled places | 982 | +0.064 | -0.137 to +0.265 | +0.294 | -0.183 | 99.26% | yes | 234 | 14029 | 2020 |
| A | r, shuffled places | 983 | +0.133 | -0.038 to +0.326 | +0.285 | -0.232 | 99.22% | yes | 234 | 14570 | 2102 |
| A | r, shuffled places | 984 | +0.200 | +0.038 to +0.384 | +0.236 | -0.164 | 99.25% | yes | 234 | 14020 | 2016 |
| B | a, T595 | 980 | -0.119 | -0.268 to +0.031 | -0.092 | +0.088 | 99.41% | yes | 478 | 23034 | 2609 |
| B | a, T595 | 981 | -0.161 | -0.272 to -0.040 | -0.046 | +0.040 | 99.35% | yes | 478 | 23025 | 2610 |
| B | a, T595 | 982 | -0.194 | -0.304 to -0.076 | -0.044 | -0.008 | 99.22% | yes | 478 | 23035 | 2550 |
| B | a, T595 | 983 | -0.105 | -0.212 to +0.007 | -0.100 | +0.036 | 99.35% | yes | 478 | 23020 | 2592 |
| B | a, T595 | 984 | -0.039 | -0.139 to +0.057 | -0.103 | +0.036 | 99.06% | yes | 478 | 23021 | 2612 |
| B | b, verse ends | 980 | +0.030 | -0.093 to +0.145 | -0.103 | +0.031 | 99.46% | yes | 478 | 32474 | 3773 |
| B | b, verse ends | 981 | -0.039 | -0.135 to +0.056 | -0.069 | +0.043 | 99.46% | yes | 478 | 32479 | 3677 |
| B | b, verse ends | 982 | +0.026 | -0.088 to +0.140 | -0.048 | +0.060 | 99.23% | yes | 478 | 32499 | 3663 |
| B | b, verse ends | 983 | -0.059 | -0.188 to +0.072 | -0.056 | +0.042 | 99.38% | yes | 478 | 32456 | 3699 |
| B | b, verse ends | 984 | -0.038 | -0.148 to +0.076 | -0.074 | +0.057 | 99.10% | yes | 478 | 32483 | 3711 |
| B | r, shuffled places | 980 | -0.039 | -0.142 to +0.058 | -0.054 | +0.074 | 99.40% | yes | 478 | 32142 | 3670 |
| B | r, shuffled places | 981 | +0.001 | -0.127 to +0.129 | -0.098 | +0.055 | 99.40% | yes | 478 | 32262 | 3595 |
| B | r, shuffled places | 982 | -0.120 | -0.258 to +0.018 | -0.064 | +0.062 | 99.21% | yes | 478 | 32524 | 3666 |
| B | r, shuffled places | 983 | -0.035 | -0.175 to +0.114 | -0.071 | +0.072 | 99.38% | yes | 478 | 32105 | 3727 |
| B | r, shuffled places | 984 | -0.041 | -0.152 to +0.074 | -0.099 | +0.027 | 99.09% | yes | 478 | 32525 | 3699 |

## How the paragraphs closed

Medians over the five seeds. Moved is the distance from T595's close, in units. Crossing is the share of closes
whose unit also holds the next place's first letter.

| Section | Closes at | Words a paragraph | Moved | Later | Earlier | Crossing | Letters in the last unit | Letters in any unit | Units used |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | T595's closes | 47.8 | 0.0 | 0% | 0% | — | 1.543 | 1.532 | 12148 |
| A | verse ends | 58.8 | 20.2 | 68% | 30% | 38% | 1.701 | 1.529 | 14975 |
| A | shuffled places | 60.1 | 20.9 | 68% | 30% | 33% | 1.705 | 1.528 | 15262 |
| B | T595's closes | 48.2 | 0.0 | 0% | 0% | — | 1.515 | 1.526 | 22943 |
| B | verse ends | 67.9 | 24.8 | 77% | 21% | 37% | 1.697 | 1.526 | 32356 |
| B | shuffled places | 67.5 | 25.0 | 76% | 23% | 33% | 1.686 | 1.526 | 32164 |

## The plain Latin Bible in the Voynich's lines

No cipher. Lengths are letters. Dropped and first word cut are T667's line rules, which were made for
manuscripts. The last column is paragraph-final D with no line rule applied.

| Section | Paragraphs close at | Poured | Paragraph-final D | 95% interval | Final lines | Continuing D | First-word D | Paragraphs | Words | Dropped | First word cut | No line rules |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | verse ends | section | +0.287 | +0.109 to +0.463 | 131 | -0.002 | +0.171 | 234 | 11036 | 402 | 403 | +0.213 |
| A | verse ends | whole Bible | +0.255 | +0.229 to +0.283 | 5870 | -0.115 | +0.302 | 11212 | 534301 | 6321 | 6326 | +0.230 |
| A | chapter ends | section | +0.372 | -0.331 to +1.143 | 13 | -0.029 | +0.132 | 25 | 11394 | 488 | 488 | +0.243 |
| A | chapter ends | whole Bible | +0.224 | +0.145 to +0.311 | 644 | -0.124 | +0.390 | 1189 | 534301 | 6764 | 6772 | +0.187 |
| B | verse ends | section | +0.166 | +0.024 to +0.309 | 308 | -0.015 | +0.113 | 477 | 23006 | 560 | 563 | +0.103 |
| B | verse ends | whole Bible | +0.260 | +0.233 to +0.285 | 7194 | -0.091 | +0.271 | 11037 | 534301 | 4153 | 4154 | +0.238 |
| B | chapter ends | section | +0.417 | +0.062 to +0.798 | 28 | -0.040 | +0.151 | 46 | 23249 | 657 | 657 | +0.337 |
| B | chapter ends | whole Bible | +0.169 | +0.099 to +0.241 | 782 | -0.107 | +0.388 | 1184 | 534301 | 4899 | 4914 | +0.153 |

## Latin length of closing words

| Text | End | Mean letters, final word | Final words | Mean letters, other words | Other words | Difference |
|---|---|---:|---:|---:|---:|---:|
| whole Bible | verse | 6.26 | 31211 | 5.31 | 503090 | +0.96 |
| whole Bible | chapter | 6.01 | 1189 | 5.36 | 533112 | +0.64 |
| the cipher's letters | verse | 5.63 | 644 | 5.22 | 10022 | +0.42 |
| the cipher's letters | chapter | 6.21 | 24 | 5.24 | 10642 | +0.97 |
