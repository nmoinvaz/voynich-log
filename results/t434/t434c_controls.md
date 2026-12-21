## T434c: after a plant stem, does the word start like a line start?

R = D_PG / D_LS: the post-stem words' shift toward line-start first glyphs, as a share of the line starts' own shift, within pages that have stem gaps (0 = mid-line starts, 1 = line starts). s = log P_LS / P_MID of the first glyph, from the other half of the pages. 95% CI from 1,000 page bootstraps.

### ZL: LS 3071, PG 599, MID 23905 tokens

| Text | Pages | PG tokens | D_PG (95% CI) | D_LS | R (95% CI) |
|---|---:|---:|---|---:|---|
| Positive control: half the post-stem words swapped for line starts | 101 | 599 | +0.583 (+0.487 to +0.676) | +0.927 | +0.629 (+0.532 to +0.734) |
| Negative control: post-stem words swapped for mid-line words of the page | 101 | 599 | -0.010 (-0.079 to +0.061) | +0.927 | -0.011 (-0.085 to +0.064) |
| Naibbe poured word for word, Voynich's s | 101 | 599 | +0.012 (-0.078 to +0.100) | +0.013 | |
| Timm poured word for word, Voynich's s | 101 | 599 | +0.031 (-0.084 to +0.141) | -0.087 | |

Controls (ZL): pass.

### IT2a: LS 3192, PG 652, MID 24704 tokens

| Text | Pages | PG tokens | D_PG (95% CI) | D_LS | R (95% CI) |
|---|---:|---:|---|---:|---|
| Positive control: half the post-stem words swapped for line starts | 103 | 652 | +0.489 (+0.379 to +0.586) | +0.930 | +0.526 (+0.401 to +0.654) |
| Negative control: post-stem words swapped for mid-line words of the page | 103 | 652 | -0.013 (-0.098 to +0.071) | +0.930 | -0.014 (-0.104 to +0.080) |
| Naibbe poured word for word, Voynich's s | 103 | 652 | +0.084 (-0.015 to +0.177) | +0.007 | |
| Timm poured word for word, Voynich's s | 103 | 652 | -0.030 (-0.159 to +0.092) | -0.019 | |

Controls (IT2a): pass.
