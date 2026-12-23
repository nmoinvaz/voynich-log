## T375: line-end letter forms (voynich_20261028/data/ZL3b-n.txt)

Excess = observed minus expected from in-line use given the rest of the word, share of the position's tokens; z against shuffling positions within each head (500 draws). Paragraph edges left out.

### End glyph (2581 line-edge tokens, 577 at stems; replication: gap vs line excess r +0.74, z 4.2)

| Glyph | Line edge excess | z | At stems excess | z |
|---|---:|---:|---:|---:|
| `m` | +0.142 | 36.2 | +0.015 | 2.6 |
| `r` | -0.118 | -16.8 | -0.068 | -5.8 |
| `l` | -0.049 | -7.6 | +0.002 | 0.1 |
| `o` | -0.021 | -6.7 | -0.035 | -4.2 |
| `y` | +0.018 | 3.9 | +0.031 | 2.7 |
| `g` | +0.016 | 11.2 | +0.001 | 0.4 |
| `d` | +0.011 | 5.2 | +0.036 | 7.2 |
| `n` | +0.011 | 4.0 | +0.016 | 3.1 |
| `s` | -0.005 | -1.6 | +0.003 | 0.5 |
| `k` | -0.002 | -2.2 | +0.003 | 1.2 |
| `u` | +0.001 | 3.3 | -0.000 | -0.0 |
| `e` | -0.001 | -2.2 | -0.003 | -1.3 |

`m` at the line end replaces (in-line endings of the same words, line-edge 449 vs in-line 209 tokens): `r` +0.03, `o` +0.00, `sh` +0.00
Undo `m` -> `r` on 543 line-edge words: used mid-line 56% as written, 77% after the swap (best other partner `l` 76%; non-form glyphs swapped to `r` 25%).

### Start glyph (2840 line-edge tokens, 603 at stems; replication: gap vs line excess r +0.72, z 3.7)

| Glyph | Line edge excess | z | At stems excess | z |
|---|---:|---:|---:|---:|
| `y` | +0.100 | 22.6 | +0.067 | 6.7 |
| `s` | +0.090 | 23.9 | +0.056 | 6.9 |
| `ch` | -0.070 | -13.0 | +0.014 | 1.1 |
| `k` | -0.058 | -13.9 | -0.038 | -5.2 |
| `l` | -0.057 | -13.0 | -0.044 | -5.7 |
| `d` | +0.035 | 5.8 | +0.055 | 4.9 |
| `t` | +0.028 | 7.4 | -0.023 | -3.7 |
| `r` | -0.022 | -8.2 | -0.016 | -3.3 |
| `q` | -0.015 | -3.9 | -0.053 | -7.4 |
| `a` | -0.011 | -5.9 | -0.007 | -1.5 |
| `cth` | -0.009 | -4.5 | -0.005 | -0.8 |
| `sh` | +0.008 | 2.1 | +0.031 | 3.2 |

`d` at the line start replaces (in-line starts of the same words, line-edge 541 vs in-line 2217 tokens): `l` +0.11, `k` +0.04, `p` +0.03
Undo `d` -> `l` on 604 line-edge words: used mid-line 83% as written, 79% after the swap (best other partner `k` 83%; non-form glyphs swapped to `l` 42%).

`s` at the line start replaces (in-line starts of the same words, line-edge 349 vs in-line 362 tokens): `q` +0.05, `l` +0.03, `ch` +0.02
Undo `s` -> `q` on 386 line-edge words: used mid-line 70% as written, 60% after the swap (best other partner `d` 77%; non-form glyphs swapped to `q` 39%).

`t` at the line start replaces (in-line starts of the same words, line-edge 190 vs in-line 503 tokens): `q` +0.06, `l` +0.05, `p` +0.01
Undo `t` -> `q` on 217 line-edge words: used mid-line 65% as written, 46% after the swap (best other partner `k` 69%; non-form glyphs swapped to `q` 39%).

`y` at the line start replaces (in-line starts of the same words, line-edge 414 vs in-line 697 tokens): `k` +0.08, `l` +0.07, `d` +0.06
Undo `y` -> `k` on 515 line-edge words: used mid-line 55% as written, 31% after the swap (best other partner `o` 58%; non-form glyphs swapped to `k` 41%).

- Rule, fixed before the run: a line-end form is a glyph with line-end excess >= 0.02 of tokens at z >= 5.0 (end side). Supported if at least one exists and each form's own excess before stems has z >= 3.0; refuted if none exists; else undecided. Corrected after a code review: the first run tested the whole stem vector's correlation, which other glyphs drive (F383). Pairings, the undo check and the start side are exploratory.
- Verdict: undecided: line-end forms do not recur before stems
