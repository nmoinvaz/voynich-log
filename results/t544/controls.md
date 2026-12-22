## T544 controls

Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.

1. p_w 1, p_h 0 against T539 B seed 630: lines byte-identical, layout byte-identical.
2. T518 classifier controls:
   - 1. Zattera's concordance, eight cells equal to the published counts: True (pass)
   - 2. T463's ZL3b regular shares (tokens/types): A 80.1/49.0, B 84.7/49.1 (pass)
   - 3. Shuffled floor: 28.5% against 86.6% (pass)
3. T529 ratio on the Voynich: A 0.95, B 1.09 (pass)
4. Adjacent pairs joining regular, Voynich: A 8.2%, B 6.8% (pass)
5. Reader on the control text: new 99.70%, T504's 99.70% (pass)
   Control text: T529 ratio 0.70, regular-join share 1.4%.

| Arm | Section | p_w | p_h | Seed | Recovered | Lines read with skips | Shared | Edges changed | Written words | 4+ half-units | Pairs split |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| grid | B | 0.85 | 0.1 | 480 | 99.47% | 0 | 0 | 0 | 23,027 | 4.6% | 1,324 |
| grid | B | 0.85 | 0.1 | 481 | 99.29% | 0 | 0 | 0 | 23,017 | 4.7% | 1,345 |
| grid | B | 0.85 | 0.1 | 482 | 99.52% | 0 | 0 | 0 | 23,026 | 4.6% | 1,361 |
| grid | B | 0.85 | 0.2 | 480 | 99.49% | 0 | 0 | 0 | 23,040 | 3.6% | 2,496 |
| grid | B | 0.85 | 0.2 | 481 | 99.39% | 0 | 0 | 0 | 23,048 | 3.6% | 2,571 |
| grid | B | 0.85 | 0.2 | 482 | 99.46% | 0 | 0 | 0 | 23,051 | 3.6% | 2,568 |
| grid | B | 0.7 | 0.1 | 480 | 99.35% | 0 | 0 | 0 | 23,031 | 12.1% | 1,578 |
| grid | B | 0.7 | 0.1 | 481 | 99.27% | 0 | 0 | 0 | 23,028 | 11.8% | 1,600 |
| grid | B | 0.7 | 0.1 | 482 | 99.43% | 0 | 0 | 0 | 23,038 | 11.9% | 1,641 |
| grid | B | 0.7 | 0.2 | 480 | 99.42% | 0 | 0 | 0 | 23,053 | 9.8% | 3,007 |
| grid | B | 0.7 | 0.2 | 481 | 99.35% | 0 | 0 | 0 | 23,047 | 9.5% | 3,037 |
| grid | B | 0.7 | 0.2 | 482 | 99.47% | 0 | 0 | 0 | 23,047 | 9.6% | 3,050 |

Cells with all three readings at 99% or more: [(0.85, 0.1), (0.85, 0.2), (0.7, 0.1), (0.7, 0.2)]. Of them with split share within 50%: [(0.85, 0.1), (0.85, 0.2), (0.7, 0.1), (0.7, 0.2)].

| Arm | Section | p_w | p_h | Seed | Recovered | Lines read with skips | Shared | Edges changed | Written words | 4+ half-units | Pairs split |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| verdict | B | 0.85 | 0.1 | 660 | 99.30% | 0 | 0 | 0 | 23,023 | 4.6% | 1,353 |
| verdict | B | 0.85 | 0.1 | 661 | 99.49% | 0 | 0 | 0 | 23,027 | 4.6% | 1,301 |
| verdict | B | 0.85 | 0.1 | 662 | 99.48% | 0 | 0 | 0 | 23,025 | 4.4% | 1,334 |
| verdict | B | 0.85 | 0.1 | 663 | 99.48% | 0 | 0 | 0 | 23,031 | 4.4% | 1,349 |
| verdict | B | 0.85 | 0.1 | 664 | 99.30% | 0 | 0 | 0 | 23,025 | 4.7% | 1,329 |
| verdict | A | 0.85 | 0.1 | 660 | 99.31% | 0 | 0 | 0 | 11,207 | 4.6% | 648 |
| verdict | A | 0.85 | 0.1 | 661 | 99.40% | 0 | 0 | 0 | 11,211 | 4.6% | 625 |
| verdict | A | 0.85 | 0.1 | 662 | 99.28% | 0 | 0 | 0 | 11,204 | 4.5% | 632 |
| verdict | A | 0.85 | 0.1 | 663 | 99.46% | 0 | 0 | 0 | 11,210 | 4.5% | 686 |
| verdict | A | 0.85 | 0.1 | 664 | 99.13% | 0 | 0 | 0 | 11,214 | 4.9% | 662 |

Verdict texts all read at 99% or more: True
