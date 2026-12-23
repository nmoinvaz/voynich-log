## Every JSON file with a twin: all leaf values

| File | Bytes identical | Leaf values | Differing |
|---|---|---|---|
| controls.json | no | 92 | /C3/values[9] |
| diagnose.json | yes | 122 | 0 |
| generated_C.json | yes | 27 | 0 |
| generated_D.json | yes | 54 | 0 |
| generated_DX.json | yes | 54 | 0 |
| generated_L.json | yes | 40 | 0 |
| generated_N.json | yes | 54 | 0 |
| generated_Q.json | yes | 54 | 0 |
| generated_U.json | yes | 54 | 0 |
| generated_V.json | yes | 54 | 0 |
| score_C.json | yes | 320 | 0 |
| score_D.json | yes | 340 | 0 |
| score_DX.json | yes | 320 | 0 |
| score_L.json | yes | 320 | 0 |
| score_N.json | yes | 320 | 0 |
| score_Q.json | yes | 320 | 0 |
| score_U.json | yes | 320 | 0 |
| score_V.json | yes | 320 | 0 |
| score_voynich.json | yes | 30 | 0 |
| topics_C3.json | no | 20 | [9] |
| topics_C4.json | yes | 20 | 0 |
| topics_C5.json | yes | 20 | 0 |

## Named numbers

| Number | Quoted in t457.md / F720 | T457 (results/t457) | Replay | |
|---|---|---|---|---|
| C1 ari | .6276 | 0.6276 | 0.6276 | same |
| C1 against_released_topics | 1.0 (>= .95) | 1.0 | 1.0 | same |
| C1 equal_pages | 225 | 225 | 225 | same |
| C1 released_ari | .6276 | 0.6276 | 0.6276 | same |
| C3 median | .198 / .132 to .284 / pass | 0.1981 | 0.1981 | same |
| C3 min |  | 0.1323 | 0.1323 | same |
| C3 max |  | 0.2845 | 0.2845 | same |
| C3 pass |  | True | True | same |
| C3 all 20 values |  | [0.1646, 0.2207, 0.2015, 0.1534, 0.2106, 0.2232, 0.1893, 0.2845, 0.1548, 0.26, 0.2376, 0.1 | [0.1646, 0.2207, 0.2015, 0.1534, 0.2106, 0.2232, 0.1893, 0.2845, 0.1548, 0.2492, 0.2376, 0 | DIFFERS |
| C4 median | .188 / .039 to .634 / fail | 0.1882 | 0.1882 | same |
| C4 min |  | 0.0387 | 0.0387 | same |
| C4 max |  | 0.6336 | 0.6336 | same |
| C4 pass |  | False | False | same |
| C4 all 20 values |  | [0.6336, 0.1844, 0.0965, 0.1322, 0.0439, 0.1594, 0.192, 0.3771, 0.0876, 0.1249, 0.2837, 0. | [0.6336, 0.1844, 0.0965, 0.1322, 0.0439, 0.1594, 0.192, 0.3771, 0.0876, 0.1249, 0.2837, 0. | same |
| C5 median | .507 / .118 to .638 / fail | 0.5072 | 0.5072 | same |
| C5 min |  | 0.1178 | 0.1178 | same |
| C5 max |  | 0.6384 | 0.6384 | same |
| C5 pass |  | False | False | same |
| C5 all 20 values |  | [0.6384, 0.1178, 0.5455, 0.5337, 0.2674, 0.4806, 0.2004, 0.2346, 0.4473, 0.2474, 0.2497, 0 | [0.6384, 0.1178, 0.5455, 0.5337, 0.2674, 0.4806, 0.2004, 0.2346, 0.4473, 0.2474, 0.2497, 0 | same |
| Voynich as published ARI | .6276 | 0.6276 | 0.6276 | same |
| Voynich as published quire null mean | .057 | 0.0574 | 0.0574 | same |
| Voynich as published quire null q95 | .147 | 0.1469 | 0.1469 | same |
| Voynich as published quire null max | .339 | 0.3393 | 0.3393 | same |
| Voynich as published quire null p | .0001 | 0.0001 | 0.0001 | same |
| Voynich line joins fixed ARI | .528 | 0.5284 | 0.5284 | same |
| Voynich line joins fixed quire null mean |  | 0.049 | 0.049 | same |
| Voynich line joins fixed quire null q95 |  | 0.1186 | 0.1186 | same |
| Voynich line joins fixed quire null max |  | 0.2785 | 0.2785 | same |
| Voynich line joins fixed quire null p |  | 0.0001 | 0.0001 | same |
| Arm D: median / range / runs >= .4 / null p < .05 | .052 / .014 to .157 / 0 / 8 | 0.052 / 0.014 to 0.157 / 0 / 8 | 0.052 / 0.014 to 0.157 / 0 / 8 | same |
| Arm D: all 20 ARI values |  | [0.0665, 0.0465, 0.0525, 0.0294, 0.0472, 0.0453, 0.0334, 0.0977, 0.1569, 0.0143, 0.0492, 0 | [0.0665, 0.0465, 0.0525, 0.0294, 0.0472, 0.0453, 0.0334, 0.0977, 0.1569, 0.0143, 0.0492, 0 | same |
| Arm DX: median / range / runs >= .4 / null p < .05 | .028 / -.009 to .088 / 0 / 2 | 0.028 / -0.009 to 0.088 / 0 / 2 | 0.028 / -0.009 to 0.088 / 0 / 2 | same |
| Arm DX: all 20 ARI values |  | [0.0001, 0.0498, 0.0122, 0.0013, 0.0677, 0.0537, 0.0583, 0.0282, 0.0236, 0.0329, 0.0884, 0 | [0.0001, 0.0498, 0.0122, 0.0013, 0.0677, 0.0537, 0.0583, 0.0282, 0.0236, 0.0329, 0.0884, 0 | same |
| Arm C: median / range / runs >= .4 / null p < .05 | .003 / -.013 to .028 / 0 / 0 | 0.003 / -0.013 to 0.028 / 0 / 0 | 0.003 / -0.013 to 0.028 / 0 / 0 | same |
| Arm C: all 20 ARI values |  | [-0.0083, -0.0022, -0.0036, -0.0117, 0.024, 0.0168, -0.0083, 0.0067, 0.0079, 0.0048, 0.018 | [-0.0083, -0.0022, -0.0036, -0.0117, 0.024, 0.0168, -0.0083, 0.0067, 0.0079, 0.0048, 0.018 | same |
| Arm Q: median / range / runs >= .4 / null p < .05 | .022 / -.002 to .051 / 0 / 5 | 0.022 / -0.002 to 0.051 / 0 / 5 | 0.022 / -0.002 to 0.051 / 0 / 5 | same |
| Arm Q: all 20 ARI values |  | [0.038, 0.0511, 0.005, 0.0273, 0.0025, 0.0218, 0.0414, 0.0456, 0.0316, 0.0224, 0.0097, 0.0 | [0.038, 0.0511, 0.005, 0.0273, 0.0025, 0.0218, 0.0414, 0.0456, 0.0316, 0.0224, 0.0097, 0.0 | same |
| Arm L: median / range / runs >= .4 / null p < .05 | .037 / -.015 to .086 / 0 / 12 | 0.037 / -0.015 to 0.086 / 0 / 12 | 0.037 / -0.015 to 0.086 / 0 / 12 | same |
| Arm L: all 20 ARI values |  | [0.0297, -0.0045, 0.0657, 0.069, 0.0654, 0.0141, 0.0211, 0.0365, 0.0504, 0.069, -0.0148, 0 | [0.0297, -0.0045, 0.0657, 0.069, 0.0654, 0.0141, 0.0211, 0.0365, 0.0504, 0.069, -0.0148, 0 | same |
| Arm N: median / range / runs >= .4 / null p < .05 | .113 / .002 to .413 / 1 / 9 | 0.113 / 0.002 to 0.413 / 1 / 9 | 0.113 / 0.002 to 0.413 / 1 / 9 | same |
| Arm N: all 20 ARI values |  | [0.1721, 0.1136, 0.0737, 0.0528, 0.1076, 0.075, 0.1304, 0.2765, 0.0683, 0.056, 0.1128, 0.1 | [0.1721, 0.1136, 0.0737, 0.0528, 0.1076, 0.075, 0.1304, 0.2765, 0.0683, 0.056, 0.1128, 0.1 | same |
| Arm V: median / range / runs >= .4 / null p < .05 | .110 / .057 to .181 / 0 / 18 | 0.110 / 0.057 to 0.181 / 0 / 18 | 0.110 / 0.057 to 0.181 / 0 / 18 | same |
| Arm V: all 20 ARI values |  | [0.0571, 0.1504, 0.0725, 0.1085, 0.1058, 0.1106, 0.1011, 0.1616, 0.1104, 0.1062, 0.1664, 0 | [0.0571, 0.1504, 0.0725, 0.1085, 0.1058, 0.1106, 0.1011, 0.1616, 0.1104, 0.1062, 0.1664, 0 | same |
| Arm U: median / range / runs >= .4 / null p < .05 | .088 / -.012 to .285 / 0 / 7 | 0.088 / -0.012 to 0.285 / 0 / 7 | 0.088 / -0.012 to 0.285 / 0 / 7 | same |
| Arm U: all 20 ARI values |  | [0.122, 0.0519, 0.0992, 0.0842, 0.0946, 0.1488, 0.062, 0.0803, -0.012, 0.0909, 0.0927, 0.2 | [0.122, 0.0519, 0.0992, 0.0842, 0.0946, 0.1488, 0.062, 0.0803, -0.012, 0.0909, 0.0927, 0.2 | same |
| shared vocabulary Voynich | .244 / .123 / .092 | {'same batch': 0.244, 'same hand and section, other quire': 0.1228, 'same quire, other han | {'same batch': 0.244, 'same hand and section, other quire': 0.1228, 'same quire, other han | same |
| ideal clusters | .749 / .514 / 1 | {'one topic per hand': 0.7488, 'same, hand 1 split evenly over two topics': 0.5137, 'one t | {'one topic per hand': 0.7488, 'same, hand 1 split evenly over two topics': 0.5137, 'one t | same |
| D against DX | 74% / p .009 | {'D higher, share of seed pairs': 0.7425, 'Mann-Whitney p': 0.009} | {'D higher, share of seed pairs': 0.7425, 'Mann-Whitney p': 0.009} | same |
| C4 hand 1 herbal pages in main topic | 48% | 0.4792 | 0.4792 | same |
| Voynich hand 1 herbal pages in main topic | 84% | 0.8438 | 0.8438 | same |
| C5 other pages in hand 1's topic | 14% | 0.1434 | 0.1434 | same |
| quire-null code equals scikit-learn on 200 orders |  | True | True | same |
| t457.md results table (13 rows) |  | " ARI | Range | Runs over .4 | Quire null p < .05 |\n|---|---|---|---|---|\n| Voynich | 0. | " ARI | Range | Runs over .4 | Quire null p < .05 |\n|---|---|---|---|---|\n| Voynich | 0. | same |
| generated texts, 160 SHA-256 (8 arms x 20 seeds) | 160 | 160 | 160 | same |
| saved .lines.jsonl files equal their generated_<arm>.json hash |  | 10 | 10 | same |

Compared 55 named items; differing: C3 all 20 values.
