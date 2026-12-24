# T1792 gate tables

## Fit: mean tune misses over seeds 1 to 3

| beta, c | B combined | B copying | B junction | A combined | A copying | A junction |
|---|---:|---:|---:|---:|---:|---:|
| 0,0.5 | 7.33 | 4.00 | 5.00 | 4.67 | 1.67 | 5.67 |
| 0,1 | 7.00 | 1.33 | 6.00 | 4.33 | 1.00 | 5.33 |
| 0.5,0 | 7.00 | 3.33 | 2.00 | 3.33 | 5.33 | 2.33 |
| 0.5,0.5 | 3.67 | 3.00 | 4.33 | 2.00 | 4.67 | 3.00 |
| 0.5,1 | 3.33 | 1.67 | 5.00 | 3.33 | 4.33 | 4.67 |
| 1,0 | 6.67 | 4.33 | 1.33 | 3.67 | 5.00 | 2.00 |
| 1,0.5 | 5.00 | 4.67 | 1.33 | 3.67 | 4.67 | 2.67 |
| 1,1 | 2.33 | 3.67 | 5.00 | 2.67 | 5.00 | 3.00 |
| 1.5,0 | 5.33 | 4.67 | 0.67 | 2.33 | 6.33 | 1.00 |
| 1.5,0.5 | 1.67 | 4.67 | 1.67 | 2.00 | 6.00 | 2.00 |
| 1.5,1 | 1.00 | 3.67 | 4.33 | 1.33 | 6.67 | 2.33 |
| 2,0 | 4.67 | 4.00 | 0.33 | 2.67 | 6.33 | 0.33 |
| 2,0.5 | 1.33 | 5.00 | 1.33 | 1.00 | 5.67 | 1.67 |
| 2,1 | 0.67 | 6.67 | 4.67 | 0.33 | 5.67 | 4.00 |
| 2.5,0 | 5.67 | 4.33 | 0.00 | 2.33 | 6.67 | 0.67 |
| 2.5,0.5 | 2.00 | 6.00 | 1.00 | 1.00 | 5.33 | 2.67 |
| 2.5,1 | 0.67 | 5.00 | 5.67 | 2.00 | 5.67 | 5.00 |
| 3,0 | 4.67 | 5.00 | 0.67 | 2.00 | 6.67 | 0.67 |
| 3,0.5 | 1.33 | 4.00 | 2.33 | 1.67 | 5.33 | 1.33 |
| 3,1 | 0.33 | 5.67 | 4.67 | 0.00 | 6.33 | 3.33 |

## B, combined target: seeds of 11 to 15 missing each trait

Picked: combined (3, 1), copying (0, 1), junction (2, 0).

| trait | half | combined | copying | junction |
|---|---:|---:|---:|---:|
| `s79:repetition_immediate_rapport` | tune | 3 | 4 | 2 |
| `s79:entropie_signe_suivant_bits` | tune | 0 | 0 | 0 |
| `s79:debut_de_ligne_bits` | tune | 0 | 5 | 0 |
| `s79:fin_de_ligne_bits` | tune | 0 | 4 | 5 |
| `s79:alignement_vertical_rapport` | tune | 1 | 0 | 4 |
| `s79:ressemblance_voisins_ecart` | tune | 0 | 0 | 5 |
| `s79:part_mots_uniques` | tune | 0 | 5 | 0 |
| `sc:oneedit` | tune | 0 | 0 | 0 |
| `sc:types` | tune | 0 | 2 | 0 |
| `sc:drift` | tune | 1 | 1 | 0 |
| `sc:halves` | tune | 0 | 5 | 5 |
| `G` | tune | 1 | 4 | 5 |
| `U_space` | tune | 0 | 5 | 0 |
| `s79:longueur_moyenne` | test | 0 | 0 | 0 |
| `s79:formes_existantes` | test | 0 | 0 | 0 |
| `s79:suites_repetees_rapport` | test | 3 | 5 | 2 |
| `s79:sens_ordre_des_mots_ecart` | test | 2 | 5 | 0 |
| `s79:types_par_mot` | test | 0 | 5 | 5 |
| `s79:mots_existants` | test | 0 | 0 | 0 |
| `sc:reset` | test | 0 | 0 | 0 |
| `sc:R` | test | 5 | 5 | 0 |
| `sc:near` | test | 0 | 0 | 5 |
| `sc:edge` | test | 5 | 5 | 0 |
| `sc:wordmi` | test | 2 | 3 | 1 |
| `removed` | test | 0 | 0 | 0 |
| `S` | test | 0 | 5 | 0 |

## B, copying target: seeds of 11 to 15 missing each trait

Picked: combined (0.5, 1), copying (0, 1), junction (0.5, 0).

| trait | half | combined | copying | junction |
|---|---:|---:|---:|---:|
| `s79:repetition_immediate_rapport` | tune | 3 | 0 | 5 |
| `s79:entropie_signe_suivant_bits` | tune | 0 | 0 | 0 |
| `s79:debut_de_ligne_bits` | tune | 0 | 0 | 0 |
| `s79:fin_de_ligne_bits` | tune | 0 | 0 | 2 |
| `s79:alignement_vertical_rapport` | tune | 0 | 0 | 2 |
| `s79:ressemblance_voisins_ecart` | tune | 0 | 0 | 5 |
| `s79:part_mots_uniques` | tune | 0 | 0 | 0 |
| `sc:oneedit` | tune | 0 | 0 | 0 |
| `sc:types` | tune | 0 | 0 | 0 |
| `sc:drift` | tune | 1 | 1 | 0 |
| `sc:halves` | tune | 2 | 0 | 0 |
| `G` | tune | 5 | 1 | 5 |
| `U_space` | tune | 0 | 0 | 0 |
| `s79:longueur_moyenne` | test | 0 | 0 | 0 |
| `s79:formes_existantes` | test | 0 | 0 | 5 |
| `s79:suites_repetees_rapport` | test | 5 | 0 | 5 |
| `s79:sens_ordre_des_mots_ecart` | test | 3 | 1 | 5 |
| `s79:types_par_mot` | test | 3 | 0 | 0 |
| `s79:mots_existants` | test | 0 | 0 | 5 |
| `sc:reset` | test | 2 | 1 | 1 |
| `sc:R` | test | 0 | 0 | 0 |
| `sc:near` | test | 1 | 0 | 5 |
| `sc:edge` | test | 0 | 0 | 5 |
| `sc:wordmi` | test | 0 | 0 | 0 |
| `removed` | test | 0 | 0 | 0 |
| `S` | test | 5 | 5 | 5 |

## B, junction target: seeds of 11 to 15 missing each trait

Picked: combined (2.5, 0.5), copying (0, 0.5), junction (2.5, 0).

| trait | half | combined | copying | junction |
|---|---:|---:|---:|---:|
| `s79:repetition_immediate_rapport` | tune | 0 | 2 | 1 |
| `s79:entropie_signe_suivant_bits` | tune | 0 | 0 | 0 |
| `s79:debut_de_ligne_bits` | tune | 0 | 0 | 0 |
| `s79:fin_de_ligne_bits` | tune | 0 | 0 | 0 |
| `s79:alignement_vertical_rapport` | tune | 2 | 5 | 1 |
| `s79:ressemblance_voisins_ecart` | tune | 2 | 4 | 0 |
| `s79:part_mots_uniques` | tune | 0 | 0 | 0 |
| `sc:oneedit` | tune | 0 | 0 | 0 |
| `sc:types` | tune | 0 | 0 | 0 |
| `sc:drift` | tune | 0 | 2 | 0 |
| `sc:halves` | tune | 0 | 0 | 0 |
| `G` | tune | 1 | 5 | 0 |
| `U_space` | tune | 0 | 5 | 0 |
| `s79:longueur_moyenne` | test | 0 | 0 | 0 |
| `s79:formes_existantes` | test | 0 | 0 | 0 |
| `s79:suites_repetees_rapport` | test | 0 | 4 | 0 |
| `s79:sens_ordre_des_mots_ecart` | test | 0 | 5 | 0 |
| `s79:types_par_mot` | test | 4 | 0 | 0 |
| `s79:mots_existants` | test | 0 | 2 | 0 |
| `sc:reset` | test | 0 | 0 | 0 |
| `sc:R` | test | 5 | 5 | 1 |
| `sc:near` | test | 5 | 5 | 0 |
| `sc:edge` | test | 3 | 5 | 0 |
| `sc:wordmi` | test | 1 | 5 | 0 |
| `removed` | test | 0 | 0 | 0 |
| `S` | test | 0 | 5 | 0 |

## A, combined target: seeds of 11 to 15 missing each trait

Picked: combined (3, 1), copying (0, 1), junction (3, 0).

| trait | half | combined | copying | junction |
|---|---:|---:|---:|---:|
| `s79:repetition_immediate_rapport` | tune | 0 | 1 | 1 |
| `s79:entropie_signe_suivant_bits` | tune | 0 | 0 | 0 |
| `s79:debut_de_ligne_bits` | tune | 0 | 5 | 2 |
| `s79:fin_de_ligne_bits` | tune | 1 | 1 | 0 |
| `s79:alignement_vertical_rapport` | tune | 0 | 0 | 1 |
| `s79:ressemblance_voisins_ecart` | tune | 0 | 0 | 0 |
| `s79:part_mots_uniques` | tune | 0 | 0 | 0 |
| `sc:oneedit` | tune | 0 | 0 | 0 |
| `sc:types` | tune | 0 | 0 | 0 |
| `sc:drift` | tune | 0 | 0 | 0 |
| `sc:halves` | tune | 0 | 5 | 0 |
| `G` | tune | 1 | 5 | 5 |
| `U_space` | tune | 0 | 5 | 0 |
| `s79:longueur_moyenne` | test | 0 | 0 | 1 |
| `s79:formes_existantes` | test | 0 | 0 | 0 |
| `s79:suites_repetees_rapport` | test | 2 | 4 | 5 |
| `s79:sens_ordre_des_mots_ecart` | test | 4 | 5 | 2 |
| `s79:types_par_mot` | test | 0 | 5 | 1 |
| `s79:mots_existants` | test | 0 | 0 | 0 |
| `sc:reset` | test | 0 | 2 | 0 |
| `sc:R` | test | 5 | 5 | 5 |
| `sc:near` | test | 0 | 0 | 5 |
| `sc:edge` | test | 5 | 5 | 5 |
| `sc:wordmi` | test | 0 | 3 | 1 |
| `removed` | test | 0 | 0 | 0 |
| `S` | test | 3 | 5 | 0 |

## A, copying target: seeds of 11 to 15 missing each trait

Picked: combined (0.5, 1), copying (0, 1), junction (1, 0).

| trait | half | combined | copying | junction |
|---|---:|---:|---:|---:|
| `s79:repetition_immediate_rapport` | tune | 0 | 0 | 4 |
| `s79:entropie_signe_suivant_bits` | tune | 0 | 0 | 0 |
| `s79:debut_de_ligne_bits` | tune | 5 | 0 | 5 |
| `s79:fin_de_ligne_bits` | tune | 0 | 2 | 3 |
| `s79:alignement_vertical_rapport` | tune | 0 | 0 | 0 |
| `s79:ressemblance_voisins_ecart` | tune | 0 | 0 | 3 |
| `s79:part_mots_uniques` | tune | 0 | 0 | 0 |
| `sc:oneedit` | tune | 0 | 0 | 0 |
| `sc:types` | tune | 2 | 0 | 0 |
| `sc:drift` | tune | 5 | 5 | 5 |
| `sc:halves` | tune | 5 | 0 | 5 |
| `G` | tune | 5 | 1 | 2 |
| `U_space` | tune | 0 | 0 | 0 |
| `s79:longueur_moyenne` | test | 0 | 0 | 0 |
| `s79:formes_existantes` | test | 0 | 0 | 5 |
| `s79:suites_repetees_rapport` | test | 5 | 2 | 5 |
| `s79:sens_ordre_des_mots_ecart` | test | 5 | 4 | 5 |
| `s79:types_par_mot` | test | 5 | 0 | 0 |
| `s79:mots_existants` | test | 0 | 0 | 5 |
| `sc:reset` | test | 1 | 1 | 1 |
| `sc:R` | test | 5 | 1 | 5 |
| `sc:near` | test | 0 | 0 | 5 |
| `sc:edge` | test | 0 | 1 | 5 |
| `sc:wordmi` | test | 5 | 0 | 5 |
| `removed` | test | 0 | 0 | 0 |
| `S` | test | 5 | 5 | 5 |

## A, junction target: seeds of 11 to 15 missing each trait

Picked: combined (3, 0.5), copying (0, 1), junction (2, 0).

| trait | half | combined | copying | junction |
|---|---:|---:|---:|---:|
| `s79:repetition_immediate_rapport` | tune | 0 | 3 | 1 |
| `s79:entropie_signe_suivant_bits` | tune | 0 | 0 | 0 |
| `s79:debut_de_ligne_bits` | tune | 2 | 5 | 0 |
| `s79:fin_de_ligne_bits` | tune | 0 | 1 | 1 |
| `s79:alignement_vertical_rapport` | tune | 2 | 5 | 2 |
| `s79:ressemblance_voisins_ecart` | tune | 0 | 2 | 0 |
| `s79:part_mots_uniques` | tune | 0 | 0 | 0 |
| `sc:oneedit` | tune | 0 | 0 | 0 |
| `sc:types` | tune | 0 | 0 | 0 |
| `sc:drift` | tune | 0 | 0 | 0 |
| `sc:halves` | tune | 0 | 4 | 0 |
| `G` | tune | 5 | 5 | 2 |
| `U_space` | tune | 0 | 5 | 0 |
| `s79:longueur_moyenne` | test | 0 | 1 | 0 |
| `s79:formes_existantes` | test | 0 | 5 | 0 |
| `s79:suites_repetees_rapport` | test | 2 | 5 | 0 |
| `s79:sens_ordre_des_mots_ecart` | test | 1 | 5 | 3 |
| `s79:types_par_mot` | test | 2 | 0 | 0 |
| `s79:mots_existants` | test | 0 | 5 | 0 |
| `sc:reset` | test | 0 | 2 | 0 |
| `sc:R` | test | 5 | 5 | 0 |
| `sc:near` | test | 5 | 5 | 0 |
| `sc:edge` | test | 5 | 5 | 0 |
| `sc:wordmi` | test | 2 | 5 | 0 |
| `removed` | test | 0 | 1 | 0 |
| `S` | test | 1 | 5 | 2 |

## Spread of `sens_ordre_des_mots_ecart` over hash seeds 0 to 4

| section | texts | mean max - min | largest max - min |
|---|---:|---:|---:|
| B | 43 | 0.0017 | 0.0036 |
| A | 38 | 0.0032 | 0.0065 |

| target | seed 0 | seed 1 | seed 2 | seed 3 | seed 4 |
|---|---:|---:|---:|---:|---:|
| B combined | 3/7/2 refuted | 4/7/2 refuted | 4/7/2 refuted | 4/7/2 refuted | 4/7/2 refuted |
| B copying | 4/1/7 refuted | 4/1/7 refuted | 4/1/7 refuted | 4/1/7 refuted | 4/1/7 refuted |
| B junction | 4/7/0 refuted | 4/7/0 refuted | 4/7/0 refuted | 4/7/0 refuted | 4/7/0 refuted |
| A combined | 4/7/4 refuted | 4/7/4 refuted | 4/7/4 refuted | 4/7/5 undecided | 4/7/4 refuted |
| A copying | 6/2/9 refuted | 6/2/9 refuted | 6/2/9 refuted | 6/2/9 refuted | 6/2/9 refuted |
| A junction | 3/9/1 refuted | 3/9/1 refuted | 3/9/1 refuted | 3/9/1 refuted | 3/9/1 refuted |
