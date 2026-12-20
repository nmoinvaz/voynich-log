| Reference | Units | Types/10k | Lag 1 | Lag 2 | Mean lags 3-10 |
|---|---:|---:|---:|---:|---:|
| Voynich A | 11,232 | 2,894 | 1.25 | 1.38 | 1.28 |
| Voynich B | 23,039 | 2,273 | 1.24 | 1.57 | 1.29 |

Bar: lag 1 >= 1.06, lag 2 >= 1.17, mean lags 3-10 >= 1.09

Positive control (Latin + 15% copies): 1.79 | 2.20 | 2.37 -> pass=True
Negative control (Voynich A page-shuffled): 1.04 | 0.90 | 1.06 -> pass=False
Apicius 7,733 words, Macer 13,967 words
677 candidate x scheme pairs; 5 pass

| Family | Source | One Voynich word = | Units | Types/10k | Lag 1 | Lag 2 | Mean 3-10 | Pass |
|---|---|---|---:|---:|---:|---:|---:|---|
| melody | Cantus chant | note | 600,000 | 16 | 1.40 | 1.99 | 1.33 | yes |
| melody | Cantus chant | neume | 600,000 | 449 | 2.57 | 2.15 | 1.47 | yes |
| melody | Cantus chant | syllable | 600,000 | 806 | 2.50 | 2.14 | 1.46 | yes |
| melody | Cantus chant | sung word | 600,000 | 3,898 | 2.32 | 1.96 | 1.59 | yes |
| melody | Cantus chant | interval | 600,000 | 12 | 1.10 | 0.82 | 1.00 | no |
| lyrics | Cantus chant, all genres | word | 600,000 | 2,258 | 0.62 | 0.98 | 1.38 | no |
| lyrics | Cantus chant, all genres | letter | 600,000 | 21 | 0.34 | 0.84 | 1.01 | no |
| lyrics | Cantus chant, all genres | chunk 1-2 | 600,000 | 303 | 0.34 | 0.90 | 1.02 | no |
| lyrics | Cantus chant, all genres | chunk 2 | 600,000 | 302 | 0.40 | 1.05 | 1.17 | no |
| lyrics | Cantus chant, all genres | chunk 3 | 600,000 | 1,863 | 0.26 | 1.22 | 1.39 | no |
| lyrics | Cantus chant, antiphon | word | 600,000 | 2,315 | 0.90 | 1.02 | 1.53 | no |
| lyrics | Cantus chant, antiphon | letter | 600,000 | 22 | 0.37 | 0.88 | 1.01 | no |
| lyrics | Cantus chant, antiphon | chunk 1-2 | 600,000 | 314 | 0.37 | 0.92 | 1.02 | no |
| lyrics | Cantus chant, antiphon | chunk 2 | 600,000 | 294 | 0.35 | 0.94 | 1.21 | no |
| lyrics | Cantus chant, antiphon | chunk 3 | 600,000 | 1,861 | 0.20 | 0.94 | 1.47 | no |
| lyrics | Cantus chant, responsory | word | 600,000 | 1,785 | 0.35 | 0.95 | 1.29 | no |
| lyrics | Cantus chant, responsory | letter | 600,000 | 23 | 0.34 | 0.86 | 1.01 | no |
| lyrics | Cantus chant, responsory | chunk 1-2 | 600,000 | 290 | 0.34 | 0.91 | 1.02 | no |
| lyrics | Cantus chant, responsory | chunk 2 | 600,000 | 294 | 0.40 | 1.04 | 1.09 | no |
| lyrics | Cantus chant, responsory | chunk 3 | 600,000 | 1,711 | 0.22 | 0.91 | 1.30 | no |
| lyrics | Cantus chant, hymn | word | 61,219 | 2,720 | 0.32 | 4.08 | 2.35 | no |
| lyrics | Cantus chant, hymn | letter | 352,396 | 21 | 0.28 | 0.78 | 0.96 | no |
| lyrics | Cantus chant, hymn | chunk 1-2 | 235,002 | 305 | 0.28 | 0.81 | 0.99 | no |
| lyrics | Cantus chant, hymn | chunk 2 | 176,198 | 305 | 0.29 | 0.56 | 1.19 | no |
| lyrics | Cantus chant, hymn | chunk 3 | 117,465 | 1,920 | 0.20 | 0.63 | 1.46 | no |
| lyrics | Cantus chant, litany | word | 4,287 | 549 | 0.02 | 0.47 | 1.62 | no |
| lyrics | Cantus chant, litany | letter | 22,552 | 23 | 0.41 | 0.74 | 0.84 | no |
| lyrics | Cantus chant, litany | chunk 1-2 | 15,095 | 258 | 0.39 | 0.61 | 0.80 | no |
| lyrics | Cantus chant, litany | chunk 2 | 11,276 | 258 | 0.22 | 0.23 | 0.64 | no |
| lyrics | Cantus chant, litany | chunk 3 | 7,517 | 1,043 | 0.00 | 0.09 | 1.21 | no |
| lyrics | Cantus chant, sequence | word | 36,204 | 4,582 | 0.17 | 1.62 | 1.75 | no |
| lyrics | Cantus chant, sequence | letter | 208,016 | 22 | 0.31 | 0.81 | 0.98 | no |
| lyrics | Cantus chant, sequence | chunk 1-2 | 138,681 | 315 | 0.29 | 0.86 | 1.00 | no |
| lyrics | Cantus chant, sequence | chunk 2 | 104,008 | 324 | 0.38 | 0.62 | 1.18 | no |
| lyrics | Cantus chant, sequence | chunk 3 | 69,338 | 2,095 | 0.43 | 1.06 | 1.71 | no |
| lyrics | Cantus chant, mass ordinary | word | 11,733 | 388 | 0.22 | 1.90 | 1.68 | no |
| lyrics | Cantus chant, mass ordinary | letter | 64,667 | 22 | 0.39 | 0.90 | 0.89 | no |
| lyrics | Cantus chant, mass ordinary | chunk 1-2 | 43,200 | 246 | 0.39 | 0.81 | 1.01 | no |
| lyrics | Cantus chant, mass ordinary | chunk 2 | 32,333 | 243 | 0.44 | 0.55 | 1.25 | no |
| lyrics | Cantus chant, mass ordinary | chunk 3 | 21,555 | 991 | 0.07 | 0.25 | 1.77 | no |
| recipe | Apicius 1-5 | word | 7,733 | 1,877 | 0.20 | 0.71 | 1.16 | no |
| recipe | Apicius 1-5 | letter | 43,948 | 22 | 0.41 | 0.80 | 1.02 | no |
| recipe | Apicius 1-5 | chunk 1-2 | 29,406 | 304 | 0.36 | 0.90 | 1.05 | no |
| recipe | Apicius 1-5 | chunk 2 | 21,974 | 300 | 0.23 | 0.70 | 1.12 | no |
| recipe | Apicius 1-5 | chunk 3 | 14,649 | 1,782 | 0.38 | 1.01 | 1.13 | no |
| herbal | Macer Floridus | word | 13,967 | 3,105 | 0.00 | 0.32 | 1.11 | no |
| herbal | Macer Floridus | letter | 81,656 | 21 | 0.42 | 0.89 | 0.99 | no |
| herbal | Macer Floridus | chunk 1-2 | 54,526 | 308 | 0.43 | 0.89 | 1.00 | no |
| herbal | Macer Floridus | chunk 2 | 40,828 | 311 | 0.63 | 0.74 | 1.02 | no |
| herbal | Macer Floridus | chunk 3 | 27,218 | 1,924 | 0.45 | 0.73 | 1.03 | no |
| table | Almanac 1400-1409 (computed) | cell | 25,571 | 72 | 0.26 | 0.22 | 1.64 | no |
| table | Almanac 1400-1409 (computed) | digit or letter | 46,452 | 23 | 0.68 | 0.63 | 0.80 | no |

psalms: 315 pairs from 63 languages; closest to the bar:
| psalms | Amharic | word | 20,494 | 4,821 | 1.10 | 1.11 | 2.57 | no |
| psalms | Tagalog | chunk 2 | 60,000 | 244 | 1.13 | 1.27 | 0.97 | no |
| psalms | Somali | chunk 1-2 | 60,000 | 342 | 1.23 | 1.03 | 0.97 | no |
| psalms | Malagasy | chunk 2 | 60,000 | 224 | 0.91 | 1.00 | 0.98 | no |
| psalms | Maori | chunk 2 | 60,000 | 110 | 0.89 | 1.17 | 0.97 | no |
| psalms | Finnish | chunk 1-2 | 60,000 | 301 | 0.98 | 0.98 | 0.99 | no |
| psalms | Kannada | letter | 60,000 | 40 | 2.13 | 1.08 | 0.91 | no |
| psalms | Somali | letter | 60,000 | 23 | 1.32 | 0.97 | 0.97 | no |

lists: 310 pairs from 62 languages; closest to the bar:
| lists | Hindi | chunk 3 | 13,710 | 3,363 | 1.38 | 1.22 | 1.27 | yes |
| lists | Chinese-tok | chunk 3 | 8,126 | 5,565 | 0.95 | 2.54 | 1.46 | no |
| lists | Chinese | chunk 3 | 8,126 | 5,565 | 0.95 | 2.54 | 1.46 | no |
| lists | Chinese-tok | chunk 2 | 12,189 | 4,046 | 0.94 | 1.44 | 1.97 | no |
| lists | Chinese | chunk 2 | 12,189 | 4,046 | 0.94 | 1.44 | 1.97 | no |
| lists | Somali | chunk 1-2 | 60,000 | 308 | 1.43 | 1.06 | 0.96 | no |
| lists | Somali | letter | 60,000 | 23 | 1.63 | 1.00 | 0.99 | no |
| lists | Finnish | letter | 60,000 | 23 | 0.91 | 0.96 | 0.99 | no |

Survivor Cantus chant note

Survivor Cantus chant neume

Survivor Cantus chant syllable

Survivor Cantus chant sung word

Survivor Hindi chunk 3
