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

Arm half: cells with all three readings at 99% or more: [(0.95, 0.1), (0.95, 0.3), (0.85, 0.1), (0.85, 0.3)]; with split share within 50% and edge in band on 2 of 3: [(0.95, 0.1), (0.85, 0.1)]; chosen: (0.95, 0.1).

Arm cell: cells with all three readings at 99% or more: [(0.95, 0.1), (0.95, 0.3), (0.85, 0.1), (0.85, 0.3)]; with split share within 50% and edge in band on 2 of 3: [(0.85, 0.3)]; chosen: (0.85, 0.3).

| Kind | Arm | Section | p_f | p_o | Seed | Recovered | Lines read with skips | Shared | Edges changed | Written words | 4+ half-units | Pairs split |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| verdict | half | B | 0.95 | 0.1 | 680 | 99.29% | 0 | 0 | 0 | 23,072 | 2.8% | 3,062 |
| verdict | half | B | 0.95 | 0.1 | 681 | 99.27% | 0 | 0 | 0 | 23,061 | 2.7% | 3,088 |
| verdict | half | B | 0.95 | 0.1 | 682 | 99.09% | 0 | 0 | 0 | 23,050 | 2.8% | 3,107 |
| verdict | half | B | 0.95 | 0.1 | 683 | 99.26% | 0 | 0 | 0 | 23,057 | 3.0% | 3,104 |
| verdict | half | B | 0.95 | 0.1 | 684 | 99.24% | 0 | 0 | 0 | 23,067 | 3.1% | 3,116 |
| verdict | half | A | 0.95 | 0.1 | 680 | 99.14% | 0 | 0 | 0 | 11,229 | 3.3% | 1,494 |
| verdict | half | A | 0.95 | 0.1 | 681 | 99.02% | 0 | 0 | 0 | 11,228 | 2.9% | 1,504 |
| verdict | half | A | 0.95 | 0.1 | 682 | 99.08% | 0 | 0 | 0 | 11,226 | 3.4% | 1,503 |
| verdict | half | A | 0.95 | 0.1 | 683 | 99.12% | 0 | 0 | 0 | 11,230 | 2.8% | 1,525 |
| verdict | half | A | 0.95 | 0.1 | 684 | 99.14% | 0 | 0 | 0 | 11,230 | 3.3% | 1,507 |
| verdict | cell | B | 0.85 | 0.3 | 680 | 99.39% | 0 | 0 | 0 | 22,996 | 8.9% | 0 |
| verdict | cell | B | 0.85 | 0.3 | 681 | 99.29% | 0 | 0 | 0 | 22,996 | 8.6% | 0 |
| verdict | cell | B | 0.85 | 0.3 | 682 | 99.30% | 0 | 0 | 0 | 22,996 | 8.6% | 0 |
| verdict | cell | B | 0.85 | 0.3 | 683 | 99.32% | 0 | 0 | 0 | 22,996 | 8.9% | 0 |
| verdict | cell | B | 0.85 | 0.3 | 684 | 99.18% | 0 | 0 | 0 | 22,996 | 9.3% | 0 |
| verdict | cell | A | 0.85 | 0.3 | 680 | 99.15% | 0 | 0 | 0 | 11,194 | 9.3% | 0 |
| verdict | cell | A | 0.85 | 0.3 | 681 | 99.16% | 0 | 0 | 0 | 11,194 | 8.6% | 0 |
| verdict | cell | A | 0.85 | 0.3 | 682 | 99.11% | 0 | 0 | 0 | 11,194 | 8.6% | 0 |
| verdict | cell | A | 0.85 | 0.3 | 683 | 99.18% | 0 | 0 | 0 | 11,194 | 8.7% | 0 |
| verdict | cell | A | 0.85 | 0.3 | 684 | 99.12% | 0 | 0 | 0 | 11,194 | 9.0% | 0 |

Arms with a verdict text read under 99%: none
Verdict, half arm: undecided
Verdict, cell arm: undecided
