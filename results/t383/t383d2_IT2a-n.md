## T383d2, exploratory: junction fingerprint of the marks (voynich_20261028/data/IT2a-n.txt)

### 1. next on body-line inner words only (T383a statistic, 300 permutations within (frame, page))

| Class | Slots with next | z next | O/E sh before q |
|---|---:|---:|---:|
| plume | 6320 | 5.4 | 1.11 |
| loop | 7042 | 0.9 | 0.98 |

### 2. Fingerprint: corr(delta, J[g] - J[written ending]) per candidate ending g, z against 1000 permutations

| Text | Class | Frames | Best g (r, z) | All g: r (z) |
|---|---|---:|---|---|
| Latin, final m suspended | vowel | 149 | `a` (+0.22, 0.9) | `a` +0.22 (0.9) `o` +0.12 (0.8) `s` +0.56 (0.7) `U` +0.55 (0.5) `i` +0.16 (-0.0) `d` +0.15 (-0.2) `m` +0.78 (-0.3) `e` -0.24 (-0.5) `A` +0.24 (-0.8) `n` -0.35 (-0.9) `r` -0.29 (-1.1) `t` -0.46 (-1.3) |
| Latin, vowels marked at random | vowel | 4860 | `t` (+0.46, 1.8) | `t` +0.46 (1.8) `e` +0.43 (1.1) `E` +0.39 (0.6) `n` -0.18 (0.2) `d` +0.17 (-0.0) `r` -0.19 (-0.2) `o` -0.07 (-0.3) `s` -0.12 (-0.5) `a` -0.05 (-0.5) `I` -0.16 (-0.7) `i` -0.54 (-1.9) `m` -0.56 (-2.1) |
| Voynich A+B | plume | 533 | `y` (+0.68, 1.7) | `y` +0.68 (1.7) `o` -0.61 (-0.5) `l` -0.70 (-1.0) `m` -0.54 (-1.1) `d` +0.45 (-1.4) `n` -0.46 (-1.6) `s` -0.34 (-1.7) `r` -0.41 (-1.7) |
| (delta: next-first shares, marked minus unmarked) | plume | | | `o` +0.011 `ch` -0.064 `q` +0.112 `d` -0.036 `sh` +0.050 `y` +0.008 `a` -0.009 `l` -0.034 `s` -0.011 `k` -0.009 `t` -0.003 `p` +0.005 `other` -0.021 |
| Voynich A+B | loop | 505 | `s` (+0.35, 1.1) | `s` +0.35 (1.1) `r` +0.17 (0.9) `m` -0.38 (0.5) `n` -0.17 (0.5) `d` +0.30 (0.0) `y` +0.10 (-0.4) `l` -0.47 (-0.4) `o` +0.09 (-1.0) |
| (delta: next-first shares, marked minus unmarked) | loop | | | `o` +0.018 `ch` -0.036 `q` -0.003 `d` -0.004 `sh` -0.011 `y` +0.009 `a` +0.015 `l` -0.006 `s` -0.000 `k` +0.000 `t` +0.009 `p` -0.001 `other` +0.010 |

- Rule (exploratory, set before this run): suspension-like if the best ending's z >= 5 with r > 0 in both transcriptions, and the Latin suspension control points to `m` at z >= 5 while the random control stays under 5.
