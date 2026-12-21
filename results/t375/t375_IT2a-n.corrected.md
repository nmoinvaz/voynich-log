## T375: line-end letter forms (voynich_20261028/data/IT2a-n.txt)

Excess = observed minus expected from in-line use given the rest of the word, share of the position's tokens; z against shuffling positions within each head (500 draws). Paragraph edges left out.

### End glyph (2588 line-edge tokens, 626 at stems; replication: gap vs line excess r +0.73, z 4.8)

| Glyph | Line edge excess | z | At stems excess | z |
|---|---:|---:|---:|---:|
| `m` | +0.152 | 33.9 | +0.016 | 3.1 |
| `r` | -0.123 | -18.2 | -0.066 | -5.9 |
| `l` | -0.053 | -7.9 | -0.007 | -0.7 |
| `y` | +0.022 | 4.9 | +0.029 | 2.6 |
| `o` | -0.020 | -6.5 | -0.032 | -3.8 |
| `d` | +0.012 | 5.7 | +0.031 | 6.1 |
| `n` | +0.010 | 3.7 | +0.018 | 3.6 |
| `g` | +0.010 | 8.1 | +0.001 | 0.6 |
| `s` | -0.003 | -0.9 | +0.008 | 1.3 |
| `e` | -0.002 | -2.5 | +0.000 | 0.0 |
| `k` | -0.002 | -2.2 | +0.003 | 1.8 |
| `sh` | -0.001 | -2.0 | -0.000 | -0.2 |

`m` at the line end replaces (in-line endings of the same words, line-edge 478 vs in-line 219 tokens): `r` +0.03, `y` +0.01, `o` +0.00
Undo `m` -> `r` on 576 line-edge words: used mid-line 56% as written, 76% after the swap (best other partner `l` 75%; non-form glyphs swapped to `r` 26%).

### Start glyph (2862 line-edge tokens, 646 at stems; replication: gap vs line excess r +0.70, z 3.2)

| Glyph | Line edge excess | z | At stems excess | z |
|---|---:|---:|---:|---:|
| `y` | +0.101 | 21.9 | +0.067 | 6.6 |
| `s` | +0.087 | 20.4 | +0.043 | 5.7 |
| `ch` | -0.071 | -13.2 | +0.024 | 1.9 |
| `l` | -0.059 | -13.4 | -0.044 | -5.9 |
| `k` | -0.054 | -12.6 | -0.035 | -5.3 |
| `d` | +0.038 | 6.1 | +0.059 | 5.3 |
| `t` | +0.028 | 7.5 | -0.021 | -3.7 |
| `r` | -0.022 | -7.8 | -0.017 | -3.5 |
| `q` | -0.019 | -5.1 | -0.051 | -7.4 |
| `a` | -0.011 | -6.5 | -0.007 | -1.6 |
| `cth` | -0.010 | -4.7 | -0.002 | -0.3 |
| `sh` | +0.007 | 1.8 | +0.024 | 2.5 |

`d` at the line start replaces (in-line starts of the same words, line-edge 542 vs in-line 2275 tokens): `l` +0.11, `k` +0.04, `p` +0.02
Undo `d` -> `l` on 599 line-edge words: used mid-line 82% as written, 80% after the swap (best other partner `k` 82%; non-form glyphs swapped to `l` 51%).

`s` at the line start replaces (in-line starts of the same words, line-edge 360 vs in-line 437 tokens): `q` +0.07, `l` +0.03, `ch` +0.01
Undo `s` -> `q` on 390 line-edge words: used mid-line 72% as written, 55% after the swap (best other partner `d` 77%; non-form glyphs swapped to `q` 38%).

`t` at the line start replaces (in-line starts of the same words, line-edge 188 vs in-line 480 tokens): `q` +0.07, `l` +0.05, `p` +0.01
Undo `t` -> `q` on 212 line-edge words: used mid-line 66% as written, 42% after the swap (best other partner `k` 71%; non-form glyphs swapped to `q` 38%).

`y` at the line start replaces (in-line starts of the same words, line-edge 428 vs in-line 750 tokens): `k` +0.09, `l` +0.08, `d` +0.06
Undo `y` -> `k` on 534 line-edge words: used mid-line 58% as written, 31% after the swap (best other partner `l` 59%; non-form glyphs swapped to `k` 47%).

- Rule, fixed before the run: a line-end form is a glyph with line-end excess >= 0.02 of tokens at z >= 5.0 (end side). Supported if at least one exists and each form's own excess before stems has z >= 3.0; refuted if none exists; else undecided. Corrected after a code review: the first run tested the whole stem vector's correlation, which other glyphs drive (F383). Pairings, the undo check and the start side are exploratory.
- Verdict: supported: line-end forms exist and recur before stems
