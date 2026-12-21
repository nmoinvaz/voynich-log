# T385a: recipe-list rhythm with i-stroke counts

Rules fixed in nmoinvaz/voynich-log#29 before the run.

## Rules (copied from the pre-registration in #29; added to this file after the run)

- **a1.** Candidates are types of <= 3 glyphs with >= 40 tokens, plus the pooled class of <= 2-glyph words. Gaps are taken between successive occurrences inside a paragraph. Null: words shuffled within paragraph, 500 times. A unit is list-like if gap CV z <= -3, gap-1 share <= the null mean, and gaps 2-5 z >= +3. Supported if a unit flags in S-B in both transcriptions; refuted if none does in either. Controls: a planted list in 50% of S-B paragraphs must flag the planted type; Latin Bible poured into S-B must flag nothing.
- **a2.** Dependence = (MI(stem; k | final) - shuffled mean) / H(k | final); variety = H(k | final). S-B is subsampled to H-B's i-token count (200 draws, 500 shuffles each). Count-like if S-B dependence <= .5 x H-B's and the variety gain is >= .10 bits, in both transcriptions. Refuted if the ratio is >= .8 or the gain < .03 bits, in both. Controls: 30% of S-B k redrawn must be count-like; S-B alternate pages against the other half must not.
- **a3.** O/E of an i-word right after the unit, against 500 within-line shuffles. Supported if S-B O/E >= 1.3, p < .01, and above H-B's. Exploratory because a1 flagged nothing.
- Low-count smoke runs (20 shuffles) were seen before this run; the rules were not changed.

## ZL

S-B 285 paragraphs, 10,820 tokens; H-B 66, 3,447; B-B 89, 6,226.

### a1: separator rhythm (planted separator `ar`)

| Text | Units tested | List-like units (gaps, CV z, gap-1 share vs null, gaps 2-5 z) |
|---|---:|---|
| Control +: S-B with planted list, 50% of paragraphs | 14 | none |
| Control +: planted list, 25% (power) | 14 | none |
| Control -: Latin Bible poured into S-B | 15 | `('<=2 glyphs',)` 1531, -4.5, 0.10/0.19, +6.1 |
| Exploratory: Apicius poured into S-B | 5 | `('<=2 glyphs',)` 658, -3.4, 0.09/0.19, +3.3 |
| Voynich S-B (recipes) | 14 | none |
| Exploratory: Voynich H-B | 6 | none |
| Exploratory: Voynich B-B | 10 | none |

- Positive control (planted separator flagged): FAIL. Negative control (Latin flags nothing): FAIL.
- Voynich S-B, closest units by CV z: `shey` (CV z -1.6, gaps 2-5 z +0.9, gap-1 0.00 vs 0.05), `y` (CV z -1.5, gaps 2-5 z +0.6, gap-1 0.00 vs 0.04), `ain` (CV z -0.5, gaps 2-5 z +0.6, gap-1 0.07 vs 0.02), `al` (CV z -0.2, gaps 2-5 z +0.5, gap-1 0.02 vs 0.05)

### a2: i-runs as counts

i-tokens: S-B 2,386, H-B 580, B-B 875. k distribution S-B 1: 0.41, 2: 0.57, 3: 0.02; H-B 1: 0.29, 2: 0.69, 3: 0.02.

| Comparison | 'Recipe' dependence | 'Herbal' dependence | Ratio | 'Recipe' H(k given final) | 'Herbal' H(k given final) | Gain (bits) | Outcome |
|---|---:|---:|---:|---:|---:|---:|---|
| Control +: S-B with 30% of k redrawn vs H-B | 0.005 | 0.021 | 0.25 | 1.254 | 0.906 | +0.348 | count-like |
| Control -: S-B alternate pages vs the other half | 0.046 | 0.021 | 2.22 | 1.047 | 1.031 | +0.016 | refuted |
| Voynich S-B vs H-B | 0.027 | 0.019 | 1.39 | 1.031 | 0.906 | +0.125 | refuted |
| Exploratory: S-B vs B-B | 0.029 | 0.086 | 0.34 | 1.042 | 1.134 | -0.093 | refuted |

- Positive control count-like: pass; negative control not count-like: pass.

### a3: i-word right after the unit (exploratory: a1 flagged nothing, pooled <= 2-glyph class)

| Section | Unit then i-word | Expected (within-line shuffles) | O/E | p |
|---|---:|---:|---:|---:|
| S-B | 231 | 210.5 | 1.10 | 0.0459 |
| H-B | 103 | 70.8 | 1.45 | 0.0020 |
| B-B (exploratory) | 88 | 88.8 | 0.99 | 0.5749 |

## IT2a

S-B 289 paragraphs, 10,673 tokens; H-B 72, 3,432; B-B 89, 6,227.

### a1: separator rhythm (planted separator `ar`)

| Text | Units tested | List-like units (gaps, CV z, gap-1 share vs null, gaps 2-5 z) |
|---|---:|---|
| Control +: S-B with planted list, 50% of paragraphs | 11 | none |
| Control +: planted list, 25% (power) | 11 | none |
| Control -: Latin Bible poured into S-B | 15 | `('<=2 glyphs',)` 1511, -4.4, 0.10/0.19, +6.0 |
| Exploratory: Apicius poured into S-B | 5 | none |
| Voynich S-B (recipes) | 11 | none |
| Exploratory: Voynich H-B | 5 | none |
| Exploratory: Voynich B-B | 9 | none |

- Positive control (planted separator flagged): FAIL. Negative control (Latin flags nothing): FAIL.
- Voynich S-B, closest units by CV z: `shey` (CV z -1.9, gaps 2-5 z +0.1, gap-1 0.00 vs 0.05), `ol` (CV z -1.0, gaps 2-5 z -0.4, gap-1 0.00 vs 0.05), `al` (CV z -0.1, gaps 2-5 z -0.7, gap-1 0.04 vs 0.05), `chol` (CV z +0.2, gaps 2-5 z +0.6, gap-1 0.00 vs 0.05)

### a2: i-runs as counts

i-tokens: S-B 2,410, H-B 582, B-B 879. k distribution S-B 1: 0.42, 2: 0.55, 3: 0.02; H-B 1: 0.29, 2: 0.70, 3: 0.02.

| Comparison | 'Recipe' dependence | 'Herbal' dependence | Ratio | 'Recipe' H(k given final) | 'Herbal' H(k given final) | Gain (bits) | Outcome |
|---|---:|---:|---:|---:|---:|---:|---|
| Control +: S-B with 30% of k redrawn vs H-B | 0.009 | 0.037 | 0.25 | 1.258 | 0.857 | +0.401 | count-like |
| Control -: S-B alternate pages vs the other half | 0.051 | 0.030 | 1.67 | 1.057 | 1.053 | +0.004 | refuted |
| Voynich S-B vs H-B | 0.027 | 0.036 | 0.74 | 1.049 | 0.857 | +0.192 | undecided |
| Exploratory: S-B vs B-B | 0.034 | 0.090 | 0.38 | 1.052 | 1.122 | -0.070 | refuted |

- Positive control count-like: pass; negative control not count-like: pass.

### a3: i-word right after the unit (exploratory: a1 flagged nothing, pooled <= 2-glyph class)

| Section | Unit then i-word | Expected (within-line shuffles) | O/E | p |
|---|---:|---:|---:|---:|
| S-B | 170 | 164.2 | 1.04 | 0.2994 |
| H-B | 85 | 64.0 | 1.33 | 0.0020 |
| B-B (exploratory) | 67 | 73.8 | 0.91 | 0.8323 |

## Verdicts

- a1: control-failed (ZL: controls FAIL, list-like units none; IT2a: controls FAIL, list-like units none)
- a2: undecided (ZL: refuted; IT2a: undecided)
- a3: exploratory, not supported (ZL: S-B O/E 1.10 p 0.0459, H-B 1.45; IT2a: S-B O/E 1.04 p 0.2994, H-B 1.33)
