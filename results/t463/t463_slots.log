# T463 results: Zattera's slot grammar on his concordance, ZL3b and GC2a

Rules, controls and decision rule: `plan.md`. Grammar read from v4j tag Checkpoint2022.11.19, reimplemented here.

## Controls

### Control 1: classifier on his concordance (Slot file, `;c` lines)

| Text | Tokens | Types | Reg tok % | Sep tok % | Uns tok % | Reg typ % | Sep typ % | Uns typ % | Verified sep typ % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Mine, his concordance | 31,317 | 5,105 | 86.6 | 10.4 | 3.0 | 51.3 | 37.1 | 11.7 | 75.2 |
| Published (note 005) | 31,317 | 5,105 | 86.6 | 10.4 | 3.0 | 51.3 | 37.1 | 11.7 | 68.3 |

| | Reg tok | Sep tok | Uns tok | Reg typ | Sep typ | Uns typ |
|---|---:|---:|---:|---:|---:|---:|
| Mine | 27,114 | 3,249 | 954 | 2,617 | 1,892 | 596 |
| Published | 27,114 | 3,249 | 954 | 2,617 | 1,892 | 596 |

Largest deviation from published: 0.05 points. Verified separable types: 1,423 of 1,892 (75.2%); his note says both 75.2% (of a count, 2,219, that exceeds the 1,892 separable types) and 68.3%.
Counts equal to his in all eight cells: True.
**Control 1: pass**

### Control 2: converter (EVA file `;c` lines through my EVA to Slot, against his Slot file)

Readable tokens: Slot file 31,317, mine from EVA 31,317; token strings in one only: 0 / 0. Examples: [] / []
**Control 2: pass**

### Control 3: floor (glyph units shuffled inside each concordance token, 20 seeded reps)

Regular token share 28.7% (range 28.4-29.0) against 86.6%; fall 57.9 points.
**Control 3: pass**

## Scores

- ZL3b: 39,026 tokens split, 38,071 readable (97.6%); A 11,223, B 23,675 readable
- GC2a: 40,701 tokens split, 39,689 readable (97.5%); A 11,430, B 25,025 readable
- IT2a: 37,919 tokens split, 37,283 readable (98.3%); A 11,191, B 22,956 readable

### Shares, whole text and by Currier language

| Text | Tokens | Types | Reg tok % | Sep tok % | Uns tok % | Reg typ % | Sep typ % | Uns typ % | Verified sep typ % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Published, concordance | 31,317 | 5,105 | 86.6 | 10.4 | 3.0 | 51.3 | 37.1 | 11.7 | 68.3 |
| His concordance, mine | 31,317 | 5,105 | 86.6 | 10.4 | 3.0 | 51.3 | 37.1 | 11.7 | 75.2 |
| ZL3b all | 38,071 | 7,561 | 81.8 | 14.0 | 4.2 | 42.7 | 43.3 | 14.0 | 74.2 |
| ZL3b A | 11,223 | 3,142 | 80.1 | 14.8 | 5.2 | 49.0 | 37.0 | 14.0 | 67.2 |
| ZL3b B | 23,675 | 4,797 | 84.7 | 12.2 | 3.1 | 49.1 | 40.5 | 10.5 | 67.1 |
| GC2a all | 39,689 | 7,123 | 84.0 | 12.0 | 4.0 | 45.0 | 40.7 | 14.3 | 74.8 |
| GC2a A | 11,430 | 3,069 | 80.8 | 14.1 | 5.1 | 49.5 | 36.6 | 13.9 | 68.6 |
| GC2a B | 25,025 | 4,428 | 87.4 | 9.7 | 2.9 | 53.4 | 35.7 | 10.9 | 68.8 |
| IT2a all | 37,283 | 7,656 | 81.5 | 14.0 | 4.5 | 43.3 | 42.0 | 14.7 | 71.5 |
| IT2a A | 11,191 | 3,258 | 79.6 | 15.0 | 5.4 | 49.5 | 36.4 | 14.1 | 65.1 |
| IT2a B | 22,956 | 4,736 | 84.7 | 12.2 | 3.2 | 50.1 | 39.0 | 10.9 | 62.8 |

### Move from the published shares, points (rule rows: ZL3b all and GC2a all)

| Text | Reg tokens | Reg types | Sep tokens | Sep types | Largest |
|---|---:|---:|---:|---:|---:|
| ZL3b all | -4.8 | -8.6 | +3.6 | +6.2 | 8.6 |
| ZL3b A | -6.5 | -2.3 | +4.4 | -0.1 | 6.5 |
| ZL3b B | -1.9 | -2.2 | +1.8 | +3.4 | 3.4 |
| GC2a all | -2.6 | -6.3 | +1.6 | +3.6 | 6.3 |
| GC2a A | -5.8 | -1.8 | +3.7 | -0.5 | 5.8 |
| GC2a B | +0.8 | +2.1 | -0.7 | -1.4 | 2.1 |
| IT2a all | -5.1 | -8.0 | +3.6 | +4.9 | 8.0 |
| IT2a A | -7.0 | -1.8 | +4.6 | -0.7 | 7.0 |
| IT2a B | -1.9 | -1.2 | +1.8 | +1.9 | 1.9 |

Rule: holds if every move <= 5 in both files; falsified if any move > 10 in either; else undecided. Largest move ZL3b 8.6, GC2a 6.3. **Verdict on the rule: undecided.**

## Exploratory (chosen after seeing the table; not in the rule)

### Size-matched: random subsample of tokens to the concordance's 31,317, 20 reps, mean (range)

| Text | Reg tok % | Sep tok % | Reg typ % | Sep typ % |
|---|---:|---:|---:|---:|
| ZL3b | 81.8 (81.6-82.0) | 14.0 (13.7-14.1) | 44.2 (44.0-44.5) | 42.2 (41.7-42.5) |
| GC2a | 83.9 (83.7-84.1) | 12.0 (11.9-12.2) | 46.8 (46.2-47.2) | 39.4 (38.7-39.9) |
| IT2a | 81.5 (81.4-81.7) | 14.0 (13.8-14.1) | 44.6 (44.3-44.9) | 41.1 (40.7-41.5) |

### Split at '.' only (uncertain spaces ',' do not split), and paragraph loci only

| Text | Tokens | Types | Reg tok % | Sep tok % | Uns tok % | Reg typ % | Sep typ % | Uns typ % | Verified sep typ % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL3b dot-only | 35,329 | 8,621 | 77.1 | 17.8 | 5.2 | 37.1 | 47.3 | 15.6 | 73.3 |
| ZL3b paragraphs only | 34,338 | 6,622 | 83.4 | 12.9 | 3.7 | 45.7 | 41.9 | 12.4 | 73.3 |
| GC2a dot-only | 37,234 | 7,843 | 80.5 | 14.9 | 4.6 | 41.1 | 44.1 | 14.7 | 74.2 |
| GC2a paragraphs only | 35,893 | 6,225 | 85.6 | 10.9 | 3.5 | 48.4 | 38.8 | 12.8 | 74.6 |
| IT2a dot-only | 37,283 | 7,656 | 81.5 | 14.0 | 4.5 | 43.3 | 42.0 | 14.7 | 71.5 |
| IT2a paragraphs only | 34,033 | 6,765 | 83.1 | 13.0 | 3.9 | 46.0 | 40.9 | 13.1 | 70.1 |

### Commonest unstructured tokens (Slot alphabet, count)

- ZL3b: [('Cos', 39), ('Ceos', 37), ('oteos', 26), ('CkaJn', 18), ('Cky', 17), ('otEos', 14), ('Cty', 13), ('CkEy', 13), ('Seos', 13), ('Sky', 13)]
- GC2a: [('Cos', 39), ('Ceos', 34), ('oteos', 26), ('Cky', 19), ('Seos', 19), ('CkaJn', 16), ('Sos', 14), ('okeos', 14), ('Sek', 14), ('Cty', 13)]
- His concordance: [('Cos', 30), ('Ceos', 26), ('CkaJn', 18), ('Cky', 16), ('oteos', 15), ('CkEy', 13), ('Cty', 12), ('Seos', 12), ('Ckal', 12), ('Sky', 11)]

