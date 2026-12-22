## T562 controls

Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.

0. Final set from Voynich B words: b g l m n r u y (as T546).
1. p_h 0.0, seed 680, section B, against `results/t546/cell/B_seed680`: lines byte-identical, layout byte-identical; reader 99.3895%, recorded 99.3895% (pass).
1. p_h 0.0, seed 680, section A, against `results/t546/cell/A_seed680`: lines byte-identical, layout byte-identical; reader 99.1514%, recorded 99.1514% (pass).
2. p_h 0.1, seed 750, section B, against `results/t557/between_B_seed750`: lines byte-identical, layout byte-identical; reader 99.2995%, recorded 99.2995% (pass).
2. p_h 0.1, seed 750, section A, against `results/t557/between_A_seed750`: lines byte-identical, layout byte-identical; reader 99.2304%, recorded 99.2304% (pass).
4. T518 classifier controls:
   - 1. Zattera's concordance, eight cells equal to the published counts: True (pass)
   - 2. T463's ZL3b regular shares (tokens/types): A 80.1/49.0, B 84.7/49.1 (pass)
   - 3. Shuffled floor: 28.5% against 86.6% (pass)

5-6. Reader at least 99%, no shared spelling, no changed edge on all 40 texts: FAIL ['A|0.05|774'].
