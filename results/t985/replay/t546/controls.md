## T546 controls

Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.

0. Final set from 22,996 Voynich B words: b g l m n r u y (as planned).
1. p_f = p_o = 1, meeting point closed, against T539 B seed 630: lines byte-identical, layout byte-identical; reader 99.70%.
2. p_f = p_o = 1 at the meeting point too (the issue's control, half arm): lines DIFFER, layout DIFFERS (expected to differ).
3. Glyph rule off, p_w .85, p_h .1, against T544 B seed 660: lines byte-identical, layout byte-identical; reader 99.3037%, T544's 99.3037%.
3. Glyph rule off, p_w .85, p_h .1, against T544 A seed 660: lines byte-identical, layout byte-identical; reader 99.3081%, T544's 99.3081%.
4. T518 classifier controls:
   - 1. Zattera's concordance, eight cells equal to the published counts: True (pass)
   - 2. T463's ZL3b regular shares (tokens/types): A 80.1/49.0, B 84.7/49.1 (pass)
   - 3. Shuffled floor: 28.5% against 86.6% (pass)
   T529 ratio on the Voynich: A 0.95, B 1.09 (pass)
   Adjacent pairs joining regular, Voynich: A 8.2%, B 6.8% (pass)

| Kind | Arm | Section | p_f | p_o | Seed | Recovered | Lines read with skips | Shared | Edges changed | Written words | 4+ half-units | Pairs split |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| grid | half | B | 0.95 | 0.1 | 480 | 99.21% | 0 | 0 | 0 | 23,062 | 3.0% | 3,093 |
| grid | half | B | 0.95 | 0.1 | 481 | 99.13% | 0 | 0 | 0 | 23,067 | 3.1% | 3,174 |
| grid | half | B | 0.95 | 0.1 | 482 | 99.45% | 0 | 0 | 0 | 23,057 | 3.2% | 3,076 |
| grid | half | B | 0.95 | 0.3 | 480 | 99.22% | 0 | 0 | 0 | 23,089 | 1.6% | 4,582 |
| grid | half | B | 0.95 | 0.3 | 481 | 99.29% | 0 | 0 | 0 | 23,095 | 1.4% | 4,598 |
| grid | half | B | 0.95 | 0.3 | 482 | 99.41% | 0 | 0 | 0 | 23,091 | 1.6% | 4,606 |
| grid | half | B | 0.85 | 0.1 | 480 | 99.25% | 0 | 0 | 0 | 23,066 | 6.1% | 3,211 |
| grid | half | B | 0.85 | 0.1 | 481 | 99.21% | 0 | 0 | 0 | 23,072 | 5.9% | 3,202 |
| grid | half | B | 0.85 | 0.1 | 482 | 99.33% | 0 | 0 | 0 | 23,065 | 6.2% | 3,208 |
| grid | half | B | 0.85 | 0.3 | 480 | 99.25% | 0 | 0 | 0 | 23,083 | 3.5% | 4,766 |
| grid | half | B | 0.85 | 0.3 | 481 | 99.20% | 0 | 0 | 0 | 23,087 | 3.3% | 4,834 |
| grid | half | B | 0.85 | 0.3 | 482 | 99.36% | 0 | 0 | 0 | 23,096 | 3.6% | 4,883 |
| grid | cell | B | 0.95 | 0.1 | 480 | 99.41% | 0 | 0 | 0 | 22,996 | 6.0% | 0 |
| grid | cell | B | 0.95 | 0.1 | 481 | 99.29% | 0 | 0 | 0 | 22,996 | 5.8% | 0 |
| grid | cell | B | 0.95 | 0.1 | 482 | 99.36% | 0 | 0 | 0 | 22,996 | 6.0% | 0 |
| grid | cell | B | 0.95 | 0.3 | 480 | 99.45% | 0 | 0 | 0 | 22,996 | 5.0% | 0 |
| grid | cell | B | 0.95 | 0.3 | 481 | 99.37% | 0 | 0 | 0 | 22,996 | 4.7% | 0 |
| grid | cell | B | 0.95 | 0.3 | 482 | 99.32% | 0 | 0 | 0 | 22,996 | 5.2% | 0 |
| grid | cell | B | 0.85 | 0.1 | 480 | 99.34% | 0 | 0 | 0 | 22,996 | 10.2% | 0 |
| grid | cell | B | 0.85 | 0.1 | 481 | 99.25% | 0 | 0 | 0 | 22,996 | 10.1% | 0 |
| grid | cell | B | 0.85 | 0.1 | 482 | 99.33% | 0 | 0 | 0 | 22,996 | 10.7% | 0 |
| grid | cell | B | 0.85 | 0.3 | 480 | 99.30% | 0 | 0 | 0 | 22,996 | 8.9% | 0 |
| grid | cell | B | 0.85 | 0.3 | 481 | 99.28% | 0 | 0 | 0 | 22,996 | 9.0% | 0 |
| grid | cell | B | 0.85 | 0.3 | 482 | 99.46% | 0 | 0 | 0 | 22,996 | 9.4% | 0 |
