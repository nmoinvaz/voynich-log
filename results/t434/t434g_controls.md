## T434g: does the scribe split a word across a line break?

Hit = last word of line k + first word of line k+1 is a word seen twice mid-line (V), and at least one of the two is not in V. Shuffled = the same last word joined to the first words of the page's other pairs. E = hit rate minus shuffled rate; 95% CIs from 1,000 page bootstraps.

### ZL

| Text | Pages | Pairs | Fragment-hit rate | Shuffled | E (95% CI) | Version 1 E, any join (95% CI) |
|---|---:|---:|---:|---:|---|---|
| Voynich with splits planted at p = 0.10 | 161 | 2266 | 0.053 | 0.003 | +0.050 (+0.043 to +0.057) | +0.081 (+0.072 to +0.091) |
| Voynich with splits planted at p = 0.03 | 161 | 2266 | 0.017 | 0.001 | +0.016 (+0.010 to +0.021) | +0.027 (+0.019 to +0.034) |
| Naibbe greedy-poured | 161 | 2264 | 0.000 | 0.000 | -0.000 (-0.000 to -0.000) | -0.001 (-0.003 to +0.001) |
| Timm greedy-poured | 161 | 2265 | 0.000 | 0.000 | +0.000 (+0.000 to +0.000) | +0.025 (+0.017 to +0.033) |

Controls (ZL): pass. Calibration E_03 = +0.016.

### IT2a

| Text | Pages | Pairs | Fragment-hit rate | Shuffled | E (95% CI) | Version 1 E, any join (95% CI) |
|---|---:|---:|---:|---:|---|---|
| Voynich with splits planted at p = 0.10 | 162 | 2481 | 0.063 | 0.005 | +0.058 (+0.049 to +0.067) | +0.082 (+0.072 to +0.091) |
| Voynich with splits planted at p = 0.03 | 162 | 2481 | 0.019 | 0.001 | +0.018 (+0.013 to +0.023) | +0.024 (+0.018 to +0.030) |
| Naibbe greedy-poured | 162 | 2476 | 0.000 | 0.000 | -0.000 (-0.000 to -0.000) | -0.003 (-0.006 to -0.001) |
| Timm greedy-poured | 162 | 2477 | 0.000 | 0.000 | -0.000 (-0.000 to +0.000) | +0.020 (+0.012 to +0.030) |

Controls (IT2a): pass. Calibration E_03 = +0.018.
