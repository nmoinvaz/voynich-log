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
