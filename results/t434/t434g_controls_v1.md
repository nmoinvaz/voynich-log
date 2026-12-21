## T434g: does the scribe split a word across a line break?

Hit = last word of line k + first word of line k+1 is a word seen twice mid-line. Shuffled = the same last word joined to the first words of the page's other pairs. E = hit rate minus shuffled rate; 95% CIs from 1,000 page bootstraps.

### ZL

| Text | Pages | Pairs | Hit rate | Shuffled | E (95% CI) |
|---|---:|---:|---:|---:|---|
| Voynich with splits planted at p = 0.10 | 161 | 2266 | 0.102 | 0.021 | +0.081 (+0.071 to +0.091) |
| Voynich with splits planted at p = 0.03 | 161 | 2266 | 0.038 | 0.012 | +0.027 (+0.020 to +0.034) |
| Naibbe greedy-poured | 161 | 2264 | 0.003 | 0.004 | -0.001 (-0.003 to +0.002) |
| Timm greedy-poured | 161 | 2265 | 0.065 | 0.040 | +0.025 (+0.017 to +0.033) |

Controls (ZL): FAIL. Calibration E_03 = +0.027.

### IT2a

| Text | Pages | Pairs | Hit rate | Shuffled | E (95% CI) |
|---|---:|---:|---:|---:|---|
| Voynich with splits planted at p = 0.10 | 162 | 2481 | 0.102 | 0.020 | +0.082 (+0.073 to +0.090) |
| Voynich with splits planted at p = 0.03 | 162 | 2481 | 0.034 | 0.010 | +0.024 (+0.018 to +0.029) |
| Naibbe greedy-poured | 162 | 2476 | 0.003 | 0.006 | -0.003 (-0.005 to -0.001) |
| Timm greedy-poured | 162 | 2477 | 0.058 | 0.038 | +0.020 (+0.012 to +0.029) |

Controls (IT2a): FAIL. Calibration E_03 = +0.024.

### Why the Timm control failed (v1)

Timm's poured pairs join into words through adjacency alone: its stream puts short words such as ar, ol, al before words they also prefix inside its vocabulary (ar+cheedy, chedy+chol, ol+daiin). Every one of its 148 ZL hits has both parts in V, and adjacent words inside its lines join at .078. E responds to word-pair coupling across the break, not only to splits. Version 2, set before any Voynich number, counts only hits where at least one part is not itself a word of V, as a cut leaves.
