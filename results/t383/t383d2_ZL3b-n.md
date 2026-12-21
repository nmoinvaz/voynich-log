## T383d2, exploratory: junction fingerprint of the marks (voynich_20261028/data/ZL3b-n.txt)

### 1. next on body-line inner words only (T383a statistic, 300 permutations within (frame, page))

| Class | Slots with next | z next | O/E sh before q |
|---|---:|---:|---:|
| plume | 6338 | 5.8 | 1.13 |
| loop | 7009 | 0.8 | 1.00 |

### 2. Fingerprint: corr(delta, J[g] - J[written ending]) per candidate ending g, z against 1000 permutations

| Text | Class | Frames | Best g (r, z) | All g: r (z) |
|---|---|---:|---|---|
| Latin, final m suspended | vowel | 152 | `U` (+0.76, 1.9) | `U` +0.76 (1.9) `s` +0.53 (1.8) `A` +0.60 (1.4) `a` +0.21 (1.0) `m` +0.56 (0.7) `d` +0.26 (0.4) `i` +0.17 (0.0) `o` -0.01 (-0.4) `r` -0.02 (-0.5) `t` -0.36 (-1.0) `e` -0.40 (-1.1) `n` -0.45 (-1.6) |
| Latin, vowels marked at random | vowel | 4865 | `n` (-0.00, 2.8) | `n` -0.00 (2.8) `E` +0.04 (2.2) `e` -0.07 (2.0) `r` +0.29 (2.0) `I` -0.01 (1.9) `t` -0.53 (0.9) `o` +0.16 (0.7) `d` +0.31 (0.5) `i` +0.28 (-0.1) `a` +0.44 (-0.6) `m` +0.33 (-1.1) `s` +0.37 (-2.8) |
| Voynich A+B | plume | 540 | `y` (+0.70, 2.1) | `y` +0.70 (2.1) `o` -0.58 (0.2) `d` +0.29 (-0.6) `s` -0.34 (-1.5) `l` -0.70 (-1.8) `m` -0.49 (-1.9) `r` -0.40 (-2.0) `n` -0.44 (-2.2) |
| (delta: next-first shares, marked minus unmarked) | plume | | | `o` +0.008 `ch` -0.058 `q` +0.115 `d` -0.032 `sh` +0.049 `a` -0.009 `y` +0.006 `l` -0.033 `k` -0.012 `s` -0.009 `t` -0.003 `p` +0.004 `other` -0.025 |
| Voynich A+B | loop | 503 | `n` (-0.21, 0.4) | `n` -0.21 (0.4) `r` +0.15 (0.3) `m` -0.56 (0.2) `s` +0.33 (0.2) `y` +0.14 (0.2) `d` +0.44 (0.0) `l` -0.54 (-1.0) `o` +0.07 (-1.7) |
| (delta: next-first shares, marked minus unmarked) | loop | | | `o` +0.014 `ch` -0.031 `q` +0.001 `d` -0.012 `sh` -0.007 `a` +0.011 `y` +0.011 `l` -0.004 `k` +0.001 `s` -0.003 `t` +0.012 `p` -0.000 `other` +0.007 |

- Rule (exploratory, set before this run): suspension-like if the best ending's z >= 5 with r > 0 in both transcriptions, and the Latin suspension control points to `m` at z >= 5 while the random control stays under 5.
