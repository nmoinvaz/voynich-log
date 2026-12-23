# T414 part 4: Benjamini–Hochberg within families

q = .05, step-up. p from the logged z (normal, one-sided upper) unless stated.

## Item 6: every Voynich look at the line-to-line first-glyph question

| Task | Transcription | Look | z | p | BH-adjusted p | Passes BH |
|---|---|---|---:|---:|---:|---|
| T343 | ZL | post-gap opening link (MI) | -1.33 | 0.91 | 1 | no |
| T343 | IT2a | post-gap opening link (MI) | -2.74 | 1 | 1 | no |
| T348 | ZL | word straight above, same first glyph | 7.00 | 1.3e-12 | 3.6e-12 | yes |
| T348 | IT2a | word straight above, same first glyph | 7.40 | 6.8e-14 | 4.8e-13 | yes |
| T355 | ZL | d = 0, position held | 2.10 | 0.018 | 0.028 | yes |
| T355 | IT2a | d = 0, position held | 2.40 | 0.0082 | 0.016 | yes |
| T356 | ZL | same whole word, line above | -10.50 | 1 | 1 | no |
| T356 | IT2a | same whole word, line above | -11.10 | 1 | 1 | no |
| T357 | ZL | d = 0, no self-matches | 6.90 | 2.6e-12 | 6.1e-12 | yes |
| T357 | IT2a | d = 0, no self-matches | 7.50 | 3.2e-14 | 4.5e-13 | yes |
| T358 | ZL | echo d = 0 (rule: z >= 4) | 7.10 | 6.2e-13 | 2.2e-12 | yes |
| T358 | IT2a | echo d = 0 (rule: z >= 4) | 7.10 | 6.2e-13 | 2.2e-12 | yes |
| T371 | ZL | lower-word bend (direction test) | 2.20 | 0.014 | 0.024 | yes |
| T371 | IT2a | lower-word bend (direction test) | 0.10 | 0.46 | 0.64 | no |

## Item 8, stem part: every glyph's excess before a plant stem (T375 end side, recomputed with its own seed and 500 draws)

### ZL (577 stem tokens, 25 glyphs)

| Glyph | Stem excess | z | p one-sided (rise) | BH adj | Passes | p two-sided | BH adj | Passes |
|---|---:|---:|---:|---:|---|---:|---:|---|
| `b` | +0.002 | 7.8 | 2.2e-15 | 5.6e-14 | yes | 4.4e-15 | 1.1e-13 | yes |
| `d` | +0.036 | 7.2 | 2.3e-13 | 2.9e-12 | yes | 4.6e-13 | 5.7e-12 | yes |
| `r` | -0.068 | -5.8 | 1 | 1 | no | 7.1e-09 | 5.9e-08 | yes |
| `ckh` | +0.003 | 4.9 | 5.2e-07 | 4.3e-06 | yes | 1e-06 | 6.5e-06 | yes |
| `o` | -0.035 | -4.2 | 1 | 1 | no | 2.9e-05 | 0.00015 | yes |
| `n` | +0.016 | 3.1 | 0.0011 | 0.0067 | yes | 0.0021 | 0.0089 | yes |
| `y` | +0.031 | 2.7 | 0.0031 | 0.015 | yes | 0.0062 | 0.022 | yes |
| `m` | +0.015 | 2.6 | 0.0049 | 0.021 | yes | 0.0099 | 0.031 | yes |
| `h` | -0.000 | -1.7 | 0.95 | 1 | no | 0.095 | 0.26 | no |
| `i` | +0.002 | 1.4 | 0.074 | 0.26 | no | 0.15 | 0.37 | no |
| `e` | -0.003 | -1.3 | 0.91 | 1 | no | 0.19 | 0.42 | no |
| `k` | +0.003 | 1.2 | 0.11 | 0.34 | no | 0.22 | 0.42 | no |
| `t` | -0.002 | -1.2 | 0.89 | 1 | no | 0.22 | 0.42 | no |
| `a` | -0.004 | -1.1 | 0.86 | 1 | no | 0.29 | 0.52 | no |
| `sh` | -0.001 | -0.9 | 0.82 | 1 | no | 0.36 | 0.6 | no |
| `p` | -0.001 | -0.8 | 0.8 | 1 | no | 0.41 | 0.64 | no |
| `ch` | +0.001 | 0.7 | 0.23 | 0.64 | no | 0.46 | 0.68 | no |
| `s` | +0.003 | 0.5 | 0.3 | 0.75 | no | 0.6 | 0.83 | no |
| `g` | +0.001 | 0.4 | 0.33 | 0.76 | no | 0.67 | 0.88 | no |
| `f` | -0.000 | -0.3 | 0.63 | 0.92 | no | 0.74 | 0.91 | no |
| `cth` | -0.000 | -0.3 | 0.6 | 0.92 | no | 0.79 | 0.91 | no |
| `j` | -0.000 | -0.2 | 0.6 | 0.92 | no | 0.8 | 0.91 | no |
| `x` | -0.000 | -0.2 | 0.58 | 0.92 | no | 0.85 | 0.92 | no |
| `l` | +0.002 | 0.1 | 0.45 | 0.92 | no | 0.9 | 0.94 | no |
| `u` | -0.000 | -0.0 | 0.51 | 0.92 | no | 0.97 | 0.97 | no |

### IT2a (626 stem tokens, 23 glyphs)

| Glyph | Stem excess | z | p one-sided (rise) | BH adj | Passes | p two-sided | BH adj | Passes |
|---|---:|---:|---:|---:|---|---:|---:|---|
| `d` | +0.031 | 6.1 | 5.3e-10 | 1.2e-08 | yes | 1.1e-09 | 2.4e-08 | yes |
| `r` | -0.066 | -5.9 | 1 | 1 | no | 4.4e-09 | 5.1e-08 | yes |
| `c` | +0.002 | 5.3 | 5.7e-08 | 6.6e-07 | yes | 1.1e-07 | 8.8e-07 | yes |
| `o` | -0.032 | -3.8 | 1 | 1 | no | 0.00017 | 0.00097 | yes |
| `ckh` | +0.003 | 3.6 | 0.00013 | 0.001 | yes | 0.00027 | 0.0012 | yes |
| `n` | +0.018 | 3.6 | 0.00018 | 0.001 | yes | 0.00036 | 0.0014 | yes |
| `m` | +0.016 | 3.1 | 0.00095 | 0.0044 | yes | 0.0019 | 0.0062 | yes |
| `y` | +0.029 | 2.6 | 0.0045 | 0.017 | yes | 0.0091 | 0.026 | yes |
| `a` | -0.007 | -2.1 | 0.98 | 1 | no | 0.039 | 0.1 | no |
| `k` | +0.003 | 1.8 | 0.036 | 0.12 | no | 0.073 | 0.17 | no |
| `s` | +0.008 | 1.3 | 0.094 | 0.27 | no | 0.19 | 0.39 | no |
| `cth` | +0.001 | 1.0 | 0.16 | 0.41 | no | 0.32 | 0.62 | no |
| `t` | -0.001 | -0.9 | 0.8 | 0.92 | no | 0.39 | 0.7 | no |
| `p` | -0.001 | -0.8 | 0.78 | 0.92 | no | 0.45 | 0.73 | no |
| `ch` | +0.001 | 0.7 | 0.24 | 0.55 | no | 0.48 | 0.73 | no |
| `l` | -0.007 | -0.7 | 0.75 | 0.92 | no | 0.51 | 0.73 | no |
| `g` | +0.001 | 0.6 | 0.27 | 0.57 | no | 0.54 | 0.74 | no |
| `h` | -0.000 | -0.4 | 0.64 | 0.86 | no | 0.73 | 0.91 | no |
| `i` | -0.000 | -0.3 | 0.62 | 0.86 | no | 0.75 | 0.91 | no |
| `sh` | -0.000 | -0.2 | 0.6 | 0.86 | no | 0.8 | 0.91 | no |
| `f` | -0.000 | -0.2 | 0.57 | 0.86 | no | 0.86 | 0.91 | no |
| `x` | -0.000 | -0.2 | 0.56 | 0.86 | no | 0.87 | 0.91 | no |
| `e` | +0.000 | 0.0 | 0.49 | 0.86 | no | 0.97 | 0.97 | no |

