# Planted-control forecast for the copying-plus-junction scribe (exploratory)

Command: `python3.14 -B -s scripts/copyjunction_forecast.py`, exit 0. Targets are texts from the scribe itself at seed 99. No model was held against a Voynich value.

A first design tuned on S79's 13 measures and tested on the scorecard core, merge and space traits. Its held-out half was mostly junction traits, and a combined target came out refuted in B (combined 3 misses, junction only 3) and undecided in A. The design below splits each trait family in half instead (seed 1792) and steps beta by .5.

Tune: `s79:repetition_immediate_rapport`, `s79:entropie_signe_suivant_bits`, `s79:debut_de_ligne_bits`, `s79:fin_de_ligne_bits`, `s79:alignement_vertical_rapport`, `s79:ressemblance_voisins_ecart`, `s79:part_mots_uniques`, `sc:oneedit`, `sc:types`, `sc:drift`, `sc:halves`, `G`, `U_space`.

Test: `s79:longueur_moyenne`, `s79:formes_existantes`, `s79:suites_repetees_rapport`, `s79:sens_ordre_des_mots_ecart`, `s79:types_par_mot`, `s79:mots_existants`, `sc:reset`, `sc:R`, `sc:near`, `sc:edge`, `sc:wordmi`, `removed`, `S`.

| section, target | picked combined | picked copying | picked junction | held-out misses (comb / copy / junc) | outcome |
|---|---|---|---|---|---|
| B, combined (beta 2, c 1) | (2.5, 1) | (0, 0.5) | (3, 0) | 0 / 8 / 6 | supported |
| B, copying only (beta 0, c 1) | (0.5, 1) | (0, 1) | (0.5, 0) | 4 / 2 / 9 | refuted |
| B, junction only (beta 2, c 0) | (2, 0.5) | (0, 0.5) | (1.5, 0) | 2 / 6 / 0 | refuted |
| A, combined (beta 2, c 1) | (3, 1) | (0, 1) | (2.5, 0) | 5 / 7 / 4 | refuted |
| A, copying only (beta 0, c 1) | (0.5, 1) | (0, 1) | (0.5, 0) | 4 / 2 / 8 | refuted |
| A, junction only (beta 2, c 0) | (1.5, 0.5) | (0, 1) | (1.5, 0) | 4 / 10 / 4 | refuted |

In B the rule calls the combined target supported and both one-part targets refuted. In A the combined target comes out refuted: the tuning picks beta 3 for a beta 2 target, and the edge traits then miss. The true model at the true setting also misses about 2 held-out traits against its own one-seed target (S, suites_repetees_rapport), which sets the noise floor the margin of 2 has to clear.
