# T743: logged seven-pair units, their fixed gates and logged sides

Read from committed result files by `scripts/t743_units.py`, before any binomial run. Detected is of 20 plants.
Side is the logged observed call at the unit's own level: excess, null (read, no excess) or not read.

| Finding | Verdict | Reading | Unit | Level | Pairs | E | Fixed plant | Cut | Detected | Fixed gate | Logged p | Side |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F743 | T662 control-failed | ZL3b | facing | 0.01 | 81 | 2.74 | +4 | 7 | 15 | untestable | - | not read |
| F743 | T662 control-failed | ZL3b | turned | 0.01 | 86 | 2.10 | +4 | 6 | 14 | untestable | - | not read |
| F743 | T662 control-failed | IT2a | facing | 0.01 | 81 | 1.19 | +4 | 4 | 16 | testable | - | not read |
| F743 | T662 control-failed | IT2a | turned | 0.01 | 86 | 1.23 | +5 | 4 | 0 | untestable | - | not read |
| F743 | T662 control-failed | GC2a | facing | 0.01 | 81 | 1.68 | +4 | 5 | 17 | testable | - | not read |
| F743 | T662 control-failed | GC2a | turned | 0.01 | 86 | 1.38 | +4 | 5 | 7 | untestable | - | not read |
| F760 | T668 supported | ZL3b | 1 | 0.01 | 1250 | 204.90 | 281 | 227 | 20 | testable | 0.0001 | excess |
| F760 | T668 supported | ZL3b | 2 | 0.01 | 1063 | 154.09 | 211 | 174 | 20 | testable | 0.0001 | excess |
| F760 | T668 supported | ZL3b | 3 | 0.01 | 888 | 102.81 | 141 | 114 | 20 | testable | 0.0001 | excess |
| F760 | T668 supported | ZL3b | 5 | 0.01 | 78 | 8.08 | 11 | 14 | 0 | untestable | - | not read |
| F760 | T668 supported | ZL3b | A-1 | 0.01 | 73 | 7.54 | 10 | 13 | 0 | untestable | - | not read |
| F760 | T668 supported | IT2a | 1 | 0.01 | 1233 | 204.88 | 281 | 227 | 20 | testable | 0.0001 | excess |
| F760 | T668 supported | IT2a | 2 | 0.01 | 1054 | 154.44 | 212 | 174 | 20 | testable | 0.0001 | excess |
| F760 | T668 supported | IT2a | 3 | 0.01 | 880 | 98.85 | 135 | 110 | 20 | testable | 0.0001 | excess |
| F760 | T668 supported | IT2a | 5 | 0.01 | 78 | 8.17 | 11 | 14 | 0 | untestable | - | not read |
| F760 | T668 supported | IT2a | A-1 | 0.01 | 71 | 7.33 | 10 | 13 | 0 | untestable | - | not read |
| F760 | T668 supported | ZL3b_davis | 2 | 0.01 | 1045 | 149.92 | 205 | 170 | 20 | testable | 0.0001 | excess |
| F780 | T701 supported | ZL3b | 1 / H | 0.01 | 1046 | 174.39 | 239 | 195 | 20 | testable | 0.0001 | excess |
| F780 | T701 supported | ZL3b | 1 / P | 0.01 | 180 | 26.76 | 37 | 34 | 20 | testable | 0.0001 | excess |
| F780 | T701 supported | ZL3b | 2 / B | 0.01 | 655 | 105.18 | 144 | 122 | 20 | testable | 0.0001 | excess |
| F780 | T701 supported | ZL3b | 2 / H | 0.01 | 212 | 21.96 | 30 | 29 | 20 | testable | 0.0006 | excess |
| F780 | T701 supported | ZL3b | 3 / S | 0.01 | 840 | 99.31 | 136 | 110 | 20 | testable | 0.0002 | excess |
| F780 | T701 supported | ZL3b | * / H | 0.01 | 1357 | 204.27 | 280 | 226 | 20 | testable | 0.0001 | excess |
| F780 | T701 supported | ZL3b | * / T | 0.01 | 195 | 26.56 | 36 | 36 | 20 | testable | 0.0001 | excess |
| F780 | T701 supported | ZL3b | 2+3 / H-B | 0.01 | 260 | 25.46 | 35 | 33 | 20 | testable | 0.0001 | excess |
| F780 | T701 supported | IT2a | 1 / H | 0.01 | 1032 | 173.26 | 237 | 194 | 20 | testable | 0.0001 | excess |
| F780 | T701 supported | IT2a | 1 / P | 0.01 | 177 | 28.37 | 39 | 36 | 18 | testable | 0.0002 | excess |
| F780 | T701 supported | IT2a | 2 / B | 0.01 | 656 | 106.58 | 146 | 124 | 20 | testable | 0.0001 | excess |
| F780 | T701 supported | IT2a | 2 / H | 0.01 | 207 | 21.13 | 29 | 28 | 20 | testable | 0.0006 | excess |
| F780 | T701 supported | IT2a | 3 / S | 0.01 | 833 | 95.68 | 131 | 106 | 20 | testable | 0.0001 | excess |
| F780 | T701 supported | IT2a | * / H | 0.01 | 1337 | 202.31 | 277 | 224 | 20 | testable | 0.0001 | excess |
| F780 | T701 supported | IT2a | * / T | 0.01 | 193 | 25.87 | 35 | 35 | 20 | testable | 0.0001 | excess |
| F780 | T701 supported | IT2a | 2+3 / H-B | 0.01 | 254 | 24.30 | 33 | 32 | 20 | testable | 0.0002 | excess |
| F788 | T705 undecided | ZL3b | cross-break | 0.05 | 516 | 19.11 | 26 | 26 | 20 | testable | 0.1615 | null |
| F788 | T705 undecided | IT2a | cross-break | 0.05 | 550 | 19.90 | 27 | 27 | 20 | testable | 0.0337 | excess |
| F795 | T707 undecided | ZL3b | 1→2 | 0.05 | 711 | 10.32 | 14 | 16 | 0 | untestable | 0.0001 | excess |
| F795 | T707 undecided | ZL3b | 2→3 | 0.05 | 649 | 121.59 | 167 | 135 | 20 | testable | 0.0001 | excess |
| F795 | T707 undecided | ZL3b | Middle | 0.05 | 1459 | 207.58 | 284 | 227 | 20 | testable | 0.0001 | excess |
| F795 | T707 undecided | ZL3b | Last | 0.05 | 492 | 53.95 | 74 | 65 | 20 | testable | 0.0001 | excess |
| F795 | T707 undecided | IT2a | 1→2 | 0.05 | 717 | 8.58 | 12 | 14 | 0 | untestable | 0.0001 | excess |
| F795 | T707 undecided | IT2a | 2→3 | 0.05 | 648 | 123.98 | 170 | 137 | 20 | testable | 0.0001 | excess |
| F795 | T707 undecided | IT2a | Middle | 0.05 | 1420 | 204.43 | 280 | 224 | 20 | testable | 0.0001 | excess |
| F795 | T707 undecided | IT2a | Last | 0.05 | 492 | 54.37 | 74 | 65 | 20 | testable | 0.0001 | excess |
| F795 | T707 undecided | GC2a | 1→2 | 0.05 | 746 | 11.75 | 16 | 18 | 0 | untestable | 0.0001 | excess |
| F795 | T707 undecided | GC2a | 2→3 | 0.05 | 667 | 122.09 | 167 | 136 | 20 | testable | 0.0001 | excess |
| F795 | T707 undecided | GC2a | Middle | 0.05 | 1367 | 195.46 | 268 | 214 | 20 | testable | 0.0001 | excess |
| F795 | T707 undecided | GC2a | Last | 0.05 | 491 | 52.80 | 72 | 64 | 20 | testable | 0.0001 | excess |
| F796 | T708 undecided | ZL3b | mid-line words | 0.05 | 19984 | 2412.92 | 3306 | 2474 | 20 | testable | 0.0157 | excess |
| F800 | T712 supported | ZL3b | 1 / A | 0.05 | 166 | 28.72 | 39 | 35 | 20 | testable | 0.0490 | excess |
| F800 | T712 supported | ZL3b | 1 / B | 0.05 | 124 | 25.68 | 35 | 31 | 20 | testable | 0.0031 | excess |
| F800 | T712 supported | ZL3b | 1 / C | 0.05 | 185 | 32.33 | 44 | 39 | 20 | testable | 0.0001 | excess |
| F800 | T712 supported | ZL3b | 1 / D | 0.05 | 107 | 23.33 | 32 | 29 | 20 | testable | 0.0025 | excess |
| F800 | T712 supported | ZL3b | 1 / F | 0.05 | 90 | 14.90 | 20 | 20 | 20 | testable | 0.3957 | null |
| F800 | T712 supported | ZL3b | 1 / G | 0.05 | 162 | 22.70 | 31 | 30 | 20 | testable | 0.0032 | excess |
| F800 | T712 supported | ZL3b | 2 / M | 0.05 | 698 | 113.02 | 155 | 126 | 20 | testable | 0.0001 | excess |
| F800 | T712 supported | ZL3b | 2 / N | 0.05 | 153 | 19.10 | 26 | 25 | 20 | testable | 0.0053 | excess |
| F800 | T712 supported | ZL3b | 3 / T | 0.05 | 767 | 91.77 | 126 | 99 | 0 | untestable | - | not read |
| F800 | T712 supported | IT2a | 1 / A | 0.05 | 166 | 29.65 | 41 | 37 | 20 | testable | 0.0840 | null |
| F800 | T712 supported | IT2a | 1 / B | 0.05 | 122 | 23.93 | 33 | 29 | 20 | testable | 0.0043 | excess |
| F800 | T712 supported | IT2a | 1 / C | 0.05 | 180 | 31.08 | 43 | 38 | 20 | testable | 0.0001 | excess |
| F800 | T712 supported | IT2a | 1 / D | 0.05 | 105 | 22.58 | 31 | 28 | 20 | testable | 0.0029 | excess |
| F800 | T712 supported | IT2a | 1 / F | 0.05 | 86 | 15.72 | 22 | 21 | 20 | testable | 0.3702 | null |
| F800 | T712 supported | IT2a | 1 / G | 0.05 | 162 | 24.39 | 33 | 32 | 20 | testable | 0.0014 | excess |
| F800 | T712 supported | IT2a | 2 / M | 0.05 | 699 | 114.42 | 157 | 127 | 20 | testable | 0.0001 | excess |
| F800 | T712 supported | IT2a | 2 / N | 0.05 | 148 | 18.89 | 26 | 24 | 20 | testable | 0.0011 | excess |
| F800 | T712 supported | IT2a | 3 / T | 0.05 | 762 | 88.35 | 121 | 96 | 6 | untestable | - | not read |
| F811 | T721 supported | ZL3b | post-stem | 0.05 | 452 | 31.36 | 43 | 39 | 20 | testable | 0.0001 | excess |
| F811 | T721 supported | ZL3b | last word before stem | 0.05 | 452 | 51.33 | - | - | - | not gated | 0.5673 | null |
| F811 | T721 supported | IT2a | post-stem | 0.05 | 465 | 33.91 | 46 | 42 | 20 | testable | 0.0002 | excess |
| F811 | T721 supported | IT2a | last word before stem | 0.05 | 465 | 50.36 | - | - | - | not gated | 0.3956 | null |
| F814 | T724 supported | ZL3b | (i) post-stem above | 0.05 | 452 | 31.36 | 43 | 39 | 20 | testable | 0.0001 | excess |
| F814 | T724 supported | ZL3b | (ii) line n opener | 0.05 | 452 | 37.56 | 51 | 46 | 20 | testable | 0.8701 | null |
| F814 | T724 supported | ZL3b | (iii) own line opener | 0.05 | 452 | 49.80 | 68 | 59 | 20 | testable | 0.0581 | null |
| F814 | T724 supported | IT2a | (i) post-stem above | 0.05 | 465 | 33.91 | 46 | 42 | 20 | testable | 0.0003 | excess |
| F814 | T724 supported | IT2a | (ii) line n opener | 0.05 | 465 | 39.24 | 54 | 48 | 20 | testable | 0.8517 | null |
| F814 | T724 supported | IT2a | (iii) own line opener | 0.05 | 465 | 51.20 | 70 | 60 | 20 | testable | 0.1019 | null |
| F821 | T726 supported | ZL3b | label pairs | 0.05 | 643 | 31.73 | 43 | 38 | 20 | testable | 0.0242 | excess |
| F821 | T726 supported | ZL3b | label under line | 0.05 | 317 | 30.34 | - | - | - | not gated | 0.9815 | null |
| F821 | T726 supported | IT2a | label pairs | 0.05 | 663 | 34.83 | 48 | 41 | 20 | testable | 0.0498 | excess |
| F821 | T726 supported | IT2a | label under line | 0.05 | 298 | 28.87 | - | - | - | not gated | 0.9940 | null |
| F822 | T732 exploratory | ZL3b | on M | 0.05 | 172 | 12.03 | 16 | 17 | 0 | untestable | 0.0189 | excess |
| F822 | T732 exploratory | GC2a | on M | 0.05 | 172 | 12.78 | 18 | 17 | 20 | testable | 0.0140 | excess |
| F822 | T732 exploratory | IT2a | on M3 | 0.05 | 120 | 11.35 | 16 | 15 | 20 | testable | 0.0499 | excess |
| F824 | T736 undecided | ZL3b | hand / 1 | 0.05 | 314 | 12.33 | 17 | 18 | 1 | untestable | - | not read |
| F824 | T736 undecided | ZL3b | hand / 2 | 0.05 | 103 | 14.33 | 20 | 20 | 20 | testable | 0.0113 | excess |
| F824 | T736 undecided | ZL3b | hand / 5 | 0.05 | 24 | 3.85 | 5 | 7 | 0 | untestable | - | not read |
| F824 | T736 undecided | ZL3b | section / B | 0.05 | 45 | 5.50 | 8 | 9 | 1 | untestable | - | not read |
| F824 | T736 undecided | ZL3b | section / H | 0.05 | 394 | 24.24 | 33 | 31 | 20 | testable | 0.0001 | excess |
| F824 | T736 undecided | ZL3b | currier / A | 0.05 | 314 | 12.33 | 17 | 18 | 1 | untestable | - | not read |
| F824 | T736 undecided | ZL3b | currier / B | 0.05 | 138 | 19.03 | 26 | 25 | 20 | testable | 0.0017 | excess |
| F824 | T736 undecided | IT2a | hand / 1 | 0.05 | 333 | 13.98 | 19 | 20 | 1 | untestable | - | not read |
| F824 | T736 undecided | IT2a | hand / 2 | 0.05 | 97 | 15.34 | 21 | 21 | 20 | testable | 0.0058 | excess |
| F824 | T736 undecided | IT2a | hand / 5 | 0.05 | 24 | 3.72 | 5 | 7 | 0 | untestable | - | not read |
| F824 | T736 undecided | IT2a | section / B | 0.05 | 39 | 5.39 | 7 | 9 | 1 | untestable | - | not read |
| F824 | T736 undecided | IT2a | section / H | 0.05 | 392 | 24.60 | 34 | 32 | 20 | testable | 0.0006 | excess |
| F824 | T736 undecided | IT2a | section / P | 0.05 | 33 | 3.92 | 5 | 7 | 1 | untestable | - | not read |
| F824 | T736 undecided | IT2a | currier / A | 0.05 | 333 | 13.98 | 19 | 20 | 1 | untestable | - | not read |
| F824 | T736 undecided | IT2a | currier / B | 0.05 | 132 | 19.92 | 27 | 26 | 20 | testable | 0.0012 | excess |
| F825 | T737 refuted | ZL3b | ring pairs | 0.05 | 177 | 17.08 | 23 | 22 | 20 | testable | 0.4330 | null |
| F825 | T737 refuted | IT2a | ring pairs | 0.05 | 184 | 17.91 | 25 | 23 | 20 | testable | 0.4030 | null |
| F840 | T730 undecided | ZL3b | (i) word above | 0.05 | 47 | 3.00 | 4 | 4 | 0 | untestable | 1.0000 | null |
| F840 | T730 undecided | ZL3b | (ii) line n opener | 0.05 | 47 | 9.00 | 12 | 10 | 0 | untestable | 1.0000 | null |
| F840 | T730 undecided | IT2a | (i) word above | 0.05 | 44 | 2.00 | 3 | 3 | 0 | untestable | 1.0000 | null |
| F840 | T730 undecided | IT2a | (ii) line n opener | 0.05 | 44 | 7.00 | 10 | 9 | 0 | untestable | 1.0000 | null |
