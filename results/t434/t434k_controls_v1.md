## T434k: do narrow lines hold shorter words?

e = elasticity of the inner words' mean length (all but first and last) with the line's width, within page. 95% CIs from 1,000 page bootstraps.

### ZL

| Text | Pages | Lines | e (95% CI) |
|---|---:|---:|---|
| own words poured, greedy | 159 | 1850 | +0.040 (-0.024 to +0.100) |
| own words poured, threshold | 160 | 1866 | +0.012 (-0.043 to +0.069) |
| own words poured, fit | 160 | 1898 | +0.060 (-0.002 to +0.129) |
| Naibbe poured, greedy | 161 | 1870 | +0.009 (-0.045 to +0.063) |
| Naibbe poured, threshold | 160 | 1856 | +0.006 (-0.041 to +0.046) |
| Naibbe poured, fit | 161 | 1895 | -0.004 (-0.075 to +0.058) |
| Timm poured, greedy | 160 | 1866 | +0.067 (-0.011 to +0.137) |
| Timm poured, threshold | 160 | 1861 | +0.076 (+0.028 to +0.124) |
| Timm poured, fit | 161 | 1888 | +0.011 (-0.051 to +0.081) |
| Plant on own-word greedy pour, half the lines | 159 | 1850 | +0.035 (-0.016 to +0.093) |
| Plant on own-word greedy pour, every line | 159 | 1850 | +0.063 (+0.015 to +0.119) |

Controls (ZL): half plant CI lower -0.016 vs B0 +0.076: FAIL. Refute bar (B0 + B_half) / 2 = +0.055.

### IT2a

| Text | Pages | Lines | e (95% CI) |
|---|---:|---:|---|
| own words poured, greedy | 156 | 1894 | -0.013 (-0.065 to +0.038) |
| own words poured, threshold | 154 | 1910 | +0.108 (+0.054 to +0.157) |
| own words poured, fit | 155 | 1928 | +0.064 (+0.007 to +0.122) |
| Naibbe poured, greedy | 157 | 1904 | +0.062 (+0.014 to +0.113) |
| Naibbe poured, threshold | 157 | 1905 | +0.009 (-0.031 to +0.055) |
| Naibbe poured, fit | 158 | 1933 | -0.005 (-0.056 to +0.043) |
| Timm poured, greedy | 156 | 1908 | +0.030 (-0.040 to +0.100) |
| Timm poured, threshold | 155 | 1895 | +0.028 (-0.026 to +0.083) |
| Timm poured, fit | 158 | 1941 | +0.055 (+0.000 to +0.112) |
| Plant on own-word greedy pour, half the lines | 156 | 1894 | +0.020 (-0.025 to +0.070) |
| Plant on own-word greedy pour, every line | 156 | 1894 | +0.045 (-0.000 to +0.095) |

Controls (IT2a): half plant CI lower -0.025 vs B0 +0.108: FAIL. Refute bar (B0 + B_half) / 2 = +0.064.

### Why the positive control failed (v1)

The plant respelled each inner word toward the line's own mean word length, (width - spaces) / word count. On a poured line that is just its current mean, so the plant added no tie to the width (full plant e +.063 / +.045). Version 2, set before any Voynich number, plants what hypothesis (b) says. A planted line holds a fixed number of words, the page's median count, and each word is respelled toward (the Voynich line's width - spaces) / that count. Narrow lines then must take short spellings.
