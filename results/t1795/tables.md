# T1795: traits against the manuscript

## Edge excess by beta

Median of seeds 1 to 3, c 1. The picked beta is bold.

| section | own | 0.25 | 0.5 | 0.75 | 1 | 1.25 | 1.5 | 2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 0.119 | 0.045 | 0.057 | 0.092 | **0.123** | 0.179 | 0.245 | 0.358 |
| B | 0.225 | 0.059 | 0.085 | 0.123 | 0.177 | **0.249** | 0.295 | 0.396 |

## Every trait

Each cell is the median of seeds 11 to 15, then the seeds that missed. ✗ marks a missed trait (3 or more of 5).
`sc:edge` sets beta and is not scored.

### Currier A, beta 1

| trait | target | copying only | copying + junction |
|---|---|---:|---:|
| `s79:repetition_immediate_rapport` | 0.972 to 1.508 | 1.041 (1/5) | 0.995 (1/5) |
| `s79:entropie_signe_suivant_bits` | 1.85 to 2.783 | 3.034 (5/5 ✗) | 2.854 (4/5 ✗) |
| `s79:debut_de_ligne_bits` | 0.103 to 0.1552 | 0.1769 (5/5 ✗) | 0.2402 (5/5 ✗) |
| `s79:fin_de_ligne_bits` | 0.0686 to 0.1032 | 0.0859 (0/5) | 0.0704 (2/5) |
| `s79:alignement_vertical_rapport` | 0.8392 to 1.603 | 1.291 (0/5) | 1.379 (0/5) |
| `s79:ressemblance_voisins_ecart` | 0.0077 to 0.03 | 0.0013 (5/5 ✗) | 0.0001 (5/5 ✗) |
| `s79:part_mots_uniques` | 0.5501 to 0.8377 | 0.6243 (0/5) | 0.74 (0/5) |
| `sc:oneedit` | 0.9989 | 0.9661 (0/5) | 0.9894 (0/5) |
| `sc:types` | 2,966 | 3,801 (5/5 ✗) | 4,693 (5/5 ✗) |
| `sc:drift` | +0.267, p 0.005 | +0.055, p 0.060 (5/5 ✗) | -0.007, p 0.592 (5/5 ✗) |
| `sc:halves` | 0.1895 | 0.1695 (0/5) | 0.1059 (5/5 ✗) |
| `G` | 1.699 | 1.988 (2/5) | 3.971 (5/5 ✗) |
| `U_space` | 0.03935 | 0.02221 (1/5) | 0.04504 (0/5) |
| `s79:longueur_moyenne` | 3.834 to 5.855 | 5.302 (0/5) | 5.513 (2/5) |
| `s79:formes_existantes` | 0.3144 to 0.4716 | 0.1041 (5/5 ✗) | 0.1477 (5/5 ✗) |
| `s79:suites_repetees_rapport` | 1.306 to 2.838 | 4.48 (5/5 ✗) | 3.007 (3/5 ✗) |
| `s79:sens_ordre_des_mots_ecart` | 0.1385 to 0.2166 | 0.1105 (4/5 ✗) | 0.2291 (3/5 ✗) |
| `s79:types_par_mot` | 0.2286 to 0.3512 | 0.3715 (5/5 ✗) | 0.4559 (5/5 ✗) |
| `s79:mots_existants` | 0.608 to 0.912 | 0.3334 (5/5 ✗) | 0.4431 (5/5 ✗) |
| `sc:reset` | -0.00472 | -0.0007474 (2/5) | -0.02622 (0/5) |
| `sc:R` | 0.08447 | 0.06813 (1/5) | 0.1186 (5/5 ✗) |
| `sc:near` | 0.2509 | 0.1245 (5/5 ✗) | 0.1583 (4/5 ✗) |
| `sc:wordmi` | 0.06049 | 0.04926 (2/5) | 0.02744 (5/5 ✗) |
| `removed` | 0.6292 | 0.5553 (0/5) | 0.6268 (0/5) |
| `S` | at least .25 | 0 (5/5 ✗) | 0 (5/5 ✗) |
| `sc:edge` | 0.1187 | 0.06137 (not scored) | 0.1376 (not scored) |
| **traits missed** | | **12** | **16** |

Fixed: none.
Broken: `G`, `sc:R`, `sc:halves`, `sc:wordmi`.

### Currier B, beta 1.25

| trait | target | copying only | copying + junction |
|---|---|---:|---:|
| `s79:repetition_immediate_rapport` | 1.078 to 1.616 | 1.242 (1/5) | 0.943 (4/5 ✗) |
| `s79:entropie_signe_suivant_bits` | 1.741 to 2.624 | 2.964 (5/5 ✗) | 2.84 (5/5 ✗) |
| `s79:debut_de_ligne_bits` | 0.1742 to 0.2641 | 0.2109 (0/5) | 0.2451 (0/5) |
| `s79:fin_de_ligne_bits` | 0.0766 to 0.1198 | 0.0849 (1/5) | 0.0734 (3/5 ✗) |
| `s79:alignement_vertical_rapport` | 1.322 to 2 | 1.47 (1/5) | 1.429 (2/5) |
| `s79:ressemblance_voisins_ecart` | 0.0023 to 0.0224 | 0.0109 (0/5) | 0.0088 (0/5) |
| `s79:part_mots_uniques` | 0.537 to 0.8137 | 0.5881 (0/5) | 0.7306 (0/5) |
| `sc:oneedit` | 0.9972 | 0.9613 (0/5) | 0.9873 (0/5) |
| `sc:types` | 2,307 | 3,630 (5/5 ✗) | 4,578 (5/5 ✗) |
| `sc:drift` | +0.255, p 0.005 | +0.065, p 0.040 (4/5 ✗) | +0.049, p 0.095 (4/5 ✗) |
| `sc:halves` | 0.2589 | 0.1633 (5/5 ✗) | 0.1264 (5/5 ✗) |
| `G` | 1.493 | 2.366 (5/5 ✗) | 4.811 (5/5 ✗) |
| `U_space` | 0.07831 | 0.01907 (5/5 ✗) | 0.07401 (0/5) |
| `s79:longueur_moyenne` | 4.07 to 6.191 | 5.195 (0/5) | 5.522 (0/5) |
| `s79:formes_existantes` | 0.3192 to 0.4788 | 0.0889 (5/5 ✗) | 0.1207 (5/5 ✗) |
| `s79:suites_repetees_rapport` | 2.857 to 4.616 | 3.817 (0/5) | 1.783 (5/5 ✗) |
| `s79:sens_ordre_des_mots_ecart` | 0.1414 to 0.2438 | 0.1497 (2/5) | 0.3084 (5/5 ✗) |
| `s79:types_par_mot` | 0.1654 to 0.2533 | 0.3211 (5/5 ✗) | 0.4078 (5/5 ✗) |
| `s79:mots_existants` | 0.6616 to 0.9924 | 0.3857 (5/5 ✗) | 0.4659 (5/5 ✗) |
| `sc:reset` | 0.01449 | -0.02812 (0/5) | -0.002042 (0/5) |
| `sc:R` | 0.1377 | 0.06849 (5/5 ✗) | 0.1989 (5/5 ✗) |
| `sc:near` | 0.2958 | 0.3117 (0/5) | 0.3462 (1/5) |
| `sc:wordmi` | 0.08052 | 0.002069 (5/5 ✗) | 0.01096 (5/5 ✗) |
| `removed` | 0.5904 | 0.5508 (0/5) | 0.6237 (0/5) |
| `S` | at least .25 | 0 (5/5 ✗) | 0 (5/5 ✗) |
| `sc:edge` | 0.2252 | 0.06385 (not scored) | 0.2457 (not scored) |
| **traits missed** | | **12** | **15** |

Fixed: `U_space`.
Broken: `s79:fin_de_ligne_bits`, `s79:repetition_immediate_rapport`, `s79:sens_ordre_des_mots_ecart`, `s79:suites_repetees_rapport`.
