## T434o (exploratory): after a stem, is `qoX` written as `oX`?

D = share of q in qoX/oX families after a stem (or at a line start) minus the mid-line share for the same rest X. 95% CIs from 1,000 page bootstraps.

### ZL: 205 families with 5+ mid-line tokens

| Text | Pages | Matched tokens | D (95% CI) |
|---|---:|---:|---|
| Negative: PG words swapped for mid-line words | 65 | 130 | +0.039 (-0.050 to +0.128) |
| Positive: then q dropped from half the qo-words | 64 | 150 | -0.251 (-0.316 to -0.190) |
| Naibbe poured with the gaps | 76 | 198 | +0.003 (-0.053 to +0.067) |
| Timm poured with the gaps | 56 | 106 | -0.043 (-0.100 to +0.017) |

Controls (ZL): pass. D_half -0.251; bar D_half / 2 = -0.125.

### IT2a: 213 families with 5+ mid-line tokens

| Text | Pages | Matched tokens | D (95% CI) |
|---|---:|---:|---|
| Negative: PG words swapped for mid-line words | 62 | 144 | -0.100 (-0.192 to -0.002) |
| Positive: then q dropped from half the qo-words | 57 | 138 | -0.261 (-0.345 to -0.174) |
| Naibbe poured with the gaps | 82 | 214 | +0.067 (+0.017 to +0.115) |
| Timm poured with the gaps | 57 | 110 | -0.029 (-0.094 to +0.040) |

Controls (IT2a): FAIL. D_half -0.261; bar D_half / 2 = -0.130.

### Why the IT2a controls failed (v1)

The mid-line reference came from the whole text. The pages with stem gaps (mostly the A herbal) write q less often for the same rest X. So mid-line words drawn from those pages already score D -.100 (IT2a), and Naibbe's poured reference shifts the same way (+.067). Version 2, set before any Voynich number, takes the reference from the mid-line words of the pages that have post-stem words (for PG) or line starts (for LS).
