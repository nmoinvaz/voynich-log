# Planted-control forecast for the untuned copying-plus-junction test (exploratory)

Command: `python3.14 -B -s scripts/copyjunction_fixed_forecast.py`, exit 0. Models: the copying scribe as T287 left it (beta 0, c 1), the same with T213's junction step at beta 2 (c 1), and junction only (beta 2, c 0), beside. Each writes seeds 11 to 15; a trait is missed if missed in 3 or more of 5; all 26 traits. Targets are texts from the scribe itself, bands around their values. No model was held against a Voynich value.

| section, target, seed | missed: copying / combined / junction only | reading |
|---|---|---|
| B, combined, seed 97 | 12 / 1 / 8 | supported |
| B, combined, seed 99 | 10 / 0 / 10 | supported |
| B, combined, seed 101 | 13 / 0 / 7 | supported |
| B, copying, seed 97 | 2 / 10 / 13 | refuted |
| B, copying, seed 99 | 2 / 11 / 13 | refuted |
| B, copying, seed 101 | 2 / 13 / 14 | refuted |
| A, combined, seed 97 | 12 / 3 / 4 | supported |
| A, combined, seed 99 | 11 / 3 / 6 | supported |
| A, combined, seed 101 | 11 / 3 / 9 | supported |
| A, copying, seed 97 | 2 / 15 / 16 | refuted |
| A, copying, seed 99 | 2 / 12 / 15 | refuted |
| A, copying, seed 101 | 5 / 12 / 11 | refuted |

All 12 read as planted, with margins of 8 or more traits. The combined model misses 0 to 3 traits against its own targets; in A it misses S, sens_ordre_des_mots_ecart and suites_repetees_rapport at every seed.
