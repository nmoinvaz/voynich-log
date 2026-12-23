| Source | Claim | Replay | Holds |
|---|---|---|---|
| F546 | Lull variants miss 9-11 of 12 on A | 9 to 11 | yes |
| F546 | and 9-10 on B | 9 to 10 | yes |
| F546 | plain Latin misses 9 / 8 | 9 / 8 | yes |
| F546 | Timm misses 7 / 4 | 7 / 4 | yes |
| F546 | never fewer than plain Latin | all variants >= Bible plain | yes |
| F546 | always more than Timm | all variants > Timm | yes |
| F546 | TableSeq 11/10 | 11/10 | yes |
| F546 | FigRot 9/10 | 9/10 | yes |
| F546 | TableRand 10/9 | 10/9 | yes |
| F546, REPORT | edge MI +.29 / +.34 vs +.12 / +.23 | +0.29 +0.34 +0.12 +0.23 | yes |
| F546, REPORT | end lock .36 vs .78 / .81 | 0.36 0.36 0.78 0.81 | yes |
| F546, REPORT | word-length CV 0 vs .35-.39 | 0.000 vs 0.35-0.39 | yes |
| F546, REPORT | types 816 or 84 per 10k vs 2,966 / 2,307 | [84, 814, 816] vs [2966, 2307] | yes |
| F546, REPORT | 816 distinct cells, 84 headings, 1,680 positions, BCTB in 7 columns, control 1 passes | control1.md | yes |
| F546 | harness reproduction failed at 1e-9 | Passes: False | yes |
| F546, REPORT | on drift only, in 6 cells | 6 cells: ['drift'] | yes |
| F546, REPORT | drift rho differs from T448 by about 3e-5 | largest 7.1e-05 | NO |
| REPORT | p values equal T448's in control 2 | 6 cells | yes |
| REPORT | exploratory re-read passes | True | yes |
| F546, REPORT | verdict control-failed as written, refuted exploratively | both lines | yes |
| REPORT | miss table A: [7, 9, 9, 11, 11, 10, 9, 10] | [7, 9, 9, 11, 11, 10, 9, 10] | yes |
| REPORT | miss table B: [4, 8, 10, 10, 10, 9, 10, 10] | [4, 8, 10, 10, 10, 9, 10, 10] | yes |
| REPORT | FigRot ties plain Latin in A, 9 vs 9 | 9 vs 9 | yes |
| REPORT | TableSeq misses edge and end lock in both layouts | match flags | yes |
| REPORT | TableSeq matches halves in B only | A False, B True | yes |
| REPORT | only the figure variants hit the end-lock band (.68) | ['FigRand', 'FigRot'], 0.68 0.68 0.68 0.69 | yes |
| REPORT | figure variants have halves undefined | nan | yes |
| REPORT | word-pair MI +1.7 to +5.1 vs +.06 / +.08 | +1.7 to +5.1 vs ['+0.06', '+0.08'] (TableSeq, TableCol, FigRot) | yes |
| REPORT | near-repeat +273% to +655% vs +25% / +29% | +273% to +655% vs [25, 29] (TableSeq, TableCol only) | yes |
| REPORT | no vocabulary drift in any Lull variant | no variant passes the drift rule | yes |
| REPORT | TableRand edge MI 0.000 | 0.000 0.000 | yes |
| REPORT | only the one-edit-neighbor trait is matched by all | ['oneedit'] | yes |
