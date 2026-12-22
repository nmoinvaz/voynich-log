## T557 controls

Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.

0. Final set from 22,996 Voynich B words: b g l m n r u y (as T546).
1. Arm inside, p_f 0.1, p_o 0.1, blind 0.85, against `results/t544/B_seed660`: lines byte-identical, layout byte-identical; reader 99.3037%, recorded 99.3037%.
1. Arm inside, p_f 0.1, p_o 0.1, blind 0.85, against `results/t544/A_seed660`: lines byte-identical, layout byte-identical; reader 99.3081%, recorded 99.3081%.
2. Arm between, p_f 0.85, p_o 0.3, blind 0.0, against `results/t546/cell/B_seed680`: lines byte-identical, layout byte-identical; reader 99.3895%, recorded 99.3895%.
2. Arm between, p_f 0.85, p_o 0.3, blind 0.0, against `results/t546/cell/A_seed680`: lines byte-identical, layout byte-identical; reader 99.1514%, recorded 99.1514%.
4. T518 classifier controls:
   - 1. Zattera's concordance, eight cells equal to the published counts: True (pass)
   - 2. T463's ZL3b regular shares (tokens/types): A 80.1/49.0, B 84.7/49.1 (pass)
   - 3. Shuffled floor: 28.5% against 86.6% (pass)
   T529 ratio on the Voynich: A 0.95, B 1.09 (pass)
   Adjacent pairs joining regular, Voynich: A 8.2%, B 6.8% (pass)

| Kind | Arm | Section | p_f | p_o | Seed | Recovered | Lines read with skips | Shared | Edges changed | Written words | Pairs split |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| grid | inside | B | 0.95 | 0.1 | 480 | 99.35% | 0 | 0 | 0 | 23,064 | 3,172 |
| grid | inside | B | 0.95 | 0.1 | 481 | 99.38% | 0 | 0 | 0 | 23,059 | 3,225 |
| grid | inside | B | 0.95 | 0.1 | 482 | 99.46% | 0 | 0 | 0 | 23,050 | 3,198 |
| grid | inside | B | 0.95 | 0.3 | 480 | 99.46% | 0 | 0 | 0 | 23,122 | 4,754 |
| grid | inside | B | 0.95 | 0.3 | 481 | 99.42% | 0 | 0 | 0 | 23,085 | 4,776 |
| grid | inside | B | 0.95 | 0.3 | 482 | 99.45% | 0 | 0 | 0 | 23,118 | 4,789 |
| grid | inside | B | 0.5 | 0.1 | 480 | 99.42% | 0 | 0 | 0 | 23,046 | 2,238 |
| grid | inside | B | 0.5 | 0.1 | 481 | 99.42% | 0 | 0 | 0 | 23,036 | 2,256 |
| grid | inside | B | 0.5 | 0.1 | 482 | 99.52% | 0 | 0 | 0 | 23,047 | 2,290 |
| grid | inside | B | 0.5 | 0.3 | 480 | 99.49% | 0 | 0 | 0 | 23,087 | 3,924 |
| grid | inside | B | 0.5 | 0.3 | 481 | 99.43% | 0 | 0 | 0 | 23,069 | 3,972 |
| grid | inside | B | 0.5 | 0.3 | 482 | 99.43% | 0 | 0 | 0 | 23,058 | 4,006 |
| grid | between | B | 0.95 | 0.1 | 480 | 99.28% | 0 | 0 | 0 | 23,020 | 1,294 |
| grid | between | B | 0.95 | 0.1 | 481 | 99.23% | 0 | 0 | 0 | 23,023 | 1,307 |
| grid | between | B | 0.95 | 0.1 | 482 | 99.30% | 0 | 0 | 0 | 23,023 | 1,334 |
| grid | between | B | 0.95 | 0.3 | 480 | 99.37% | 0 | 0 | 0 | 23,026 | 1,265 |
| grid | between | B | 0.95 | 0.3 | 481 | 99.28% | 0 | 0 | 0 | 23,021 | 1,287 |
| grid | between | B | 0.95 | 0.3 | 482 | 99.36% | 0 | 0 | 0 | 23,023 | 1,304 |
| grid | between | B | 0.85 | 0.1 | 480 | 99.27% | 0 | 0 | 0 | 23,037 | 1,423 |
| grid | between | B | 0.85 | 0.1 | 481 | 99.32% | 0 | 0 | 0 | 23,026 | 1,443 |
| grid | between | B | 0.85 | 0.1 | 482 | 99.29% | 0 | 0 | 0 | 23,035 | 1,502 |
| grid | between | B | 0.85 | 0.3 | 480 | 99.28% | 0 | 0 | 0 | 23,020 | 1,389 |
| grid | between | B | 0.85 | 0.3 | 481 | 99.27% | 0 | 0 | 0 | 23,027 | 1,406 |
| grid | between | B | 0.85 | 0.3 | 482 | 99.35% | 0 | 0 | 0 | 23,031 | 1,466 |

Arm inside: cells with all three readings at 99% or more: [(0.95, 0.1), (0.95, 0.3), (0.5, 0.1), (0.5, 0.3)]; with split share within 25%: [(0.5, 0.1)]; chosen: (0.5, 0.1).

Arm between: cells with all three readings at 99% or more: [(0.95, 0.1), (0.95, 0.3), (0.85, 0.1), (0.85, 0.3)]; with split share within 25%: [(0.95, 0.3), (0.85, 0.3)]; chosen: (0.85, 0.3).

| Kind | Arm | Section | p_f | p_o | Seed | Recovered | Lines read with skips | Shared | Edges changed | Written words | Pairs split |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| verdict | inside | B | 0.5 | 0.1 | 750 | 99.44% | 0 | 0 | 0 | 23,049 | 2,242 |
| verdict | inside | B | 0.5 | 0.1 | 751 | 99.38% | 0 | 0 | 0 | 23,036 | 2,203 |
| verdict | inside | B | 0.5 | 0.1 | 752 | 99.40% | 0 | 0 | 0 | 23,041 | 2,251 |
| verdict | inside | B | 0.5 | 0.1 | 753 | 99.59% | 0 | 0 | 0 | 23,041 | 2,166 |
| verdict | inside | B | 0.5 | 0.1 | 754 | 99.44% | 0 | 0 | 0 | 23,036 | 2,259 |
| verdict | inside | A | 0.5 | 0.1 | 750 | 99.28% | 0 | 0 | 0 | 11,228 | 1,121 |
| verdict | inside | A | 0.5 | 0.1 | 751 | 99.30% | 0 | 0 | 0 | 11,220 | 1,068 |
| verdict | inside | A | 0.5 | 0.1 | 752 | 99.21% | 0 | 0 | 0 | 11,221 | 1,140 |
| verdict | inside | A | 0.5 | 0.1 | 753 | 99.30% | 0 | 0 | 0 | 11,215 | 1,076 |
| verdict | inside | A | 0.5 | 0.1 | 754 | 99.38% | 0 | 0 | 0 | 11,211 | 1,133 |
| verdict | between | B | 0.85 | 0.3 | 750 | 99.30% | 0 | 0 | 0 | 23,023 | 1,396 |
| verdict | between | B | 0.85 | 0.3 | 751 | 99.32% | 0 | 0 | 0 | 23,022 | 1,363 |
| verdict | between | B | 0.85 | 0.3 | 752 | 99.34% | 0 | 0 | 0 | 23,023 | 1,438 |
| verdict | between | B | 0.85 | 0.3 | 753 | 99.36% | 0 | 0 | 0 | 23,029 | 1,387 |
| verdict | between | B | 0.85 | 0.3 | 754 | 99.32% | 0 | 0 | 0 | 23,024 | 1,478 |
| verdict | between | A | 0.85 | 0.3 | 750 | 99.23% | 0 | 0 | 0 | 11,201 | 722 |
| verdict | between | A | 0.85 | 0.3 | 751 | 99.17% | 0 | 0 | 0 | 11,208 | 655 |
| verdict | between | A | 0.85 | 0.3 | 752 | 99.33% | 0 | 0 | 0 | 11,207 | 709 |
| verdict | between | A | 0.85 | 0.3 | 753 | 99.31% | 0 | 0 | 0 | 11,206 | 685 |
| verdict | between | A | 0.85 | 0.3 | 754 | 99.29% | 0 | 0 | 0 | 11,205 | 714 |

Arms with a verdict text read under 99%: none
Arm inside: does not pass {'B': {'split': 0.4612758694260721, 'edge': 5, 'R': 0, 'split_ok': True, 'edge_ok': True, 'R_ok': False}, 'A': {'split': 0.3748271092669433, 'edge': 0, 'R': 0, 'split_ok': True, 'edge_ok': False, 'R_ok': False}}
Arm between: does not pass {'B': {'split': 0.33029931734640294, 'edge': 0, 'R': 0, 'split_ok': True, 'edge_ok': False, 'R_ok': False}, 'A': {'split': 0.2652200120554551, 'edge': 0, 'R': 0, 'split_ok': True, 'edge_ok': False, 'R_ok': False}}
