**Test 1: control failure, then a fixed null (before any Voynich scoring)**

- v1 control-failed: Latin Bible chunks gave z 4.8 in core mode (bar 3). Cause: null windows were drawn only outside the head, so a word found only in the head had E = 0. File: `results/t386/galen_slot_v1_zl.md`.
- v2: the page is cut into 12-word blocks aligned on the paragraph start; E(x) averages over all blocks, and the null lets a random block play the head (exchangeable, as T373). Controls now pass (ZL layout): Bible chunks z 2.6 core / 0.4 whole; planted formula z 59.5 plain / 65.1 homophones (core), 55.3 plain (whole).
- Amendment to the rule, made on control data only: the whole-word mode's planted excess uses the plain-spelling formula, since the homophone version randomises whole forms by construction (its whole-mode excess is .19 against 3.67 plain). Core mode still uses the homophone version (2.61).
