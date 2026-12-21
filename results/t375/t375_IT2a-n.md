## T375: line-end letter forms (voynich_20261028/data/IT2a-n.txt)

Excess = observed minus expected from in-line use given the rest of the word, share of the position's tokens; z against shuffling positions within each head (500 draws). Paragraph edges left out.

### End glyph (2588 line-edge tokens, 626 at stems; replication: gap vs line excess r +0.73, z 4.8)

| Glyph | Line edge excess | z | At stems excess | z |
|---|---:|---:|---:|---:|
| `m` | +0.161 | 33.9 | +0.007 | 3.1 |
| `y` | +0.146 | 4.9 | +0.175 | 2.6 |
| `r` | -0.093 | -18.2 | -0.051 | -5.9 |
| `l` | -0.030 | -7.9 | +0.013 | -0.7 |
| `n` | +0.029 | 3.7 | +0.033 | 3.6 |
| `o` | -0.024 | -6.5 | -0.027 | -3.8 |
| `e` | -0.015 | -2.5 | -0.012 | 0.0 |
| `k` | -0.014 | -2.2 | -0.008 | 1.8 |
| `sh` | -0.014 | -2.0 | -0.013 | -0.2 |
| `ch` | -0.014 | -1.6 | -0.012 | 0.7 |
| `p` | -0.014 | -1.7 | -0.013 | -0.8 |
| `a` | -0.013 | -0.9 | -0.017 | -2.1 |

`m` at the line end replaces (in-line endings of the same words, line-edge 478 vs in-line 219 tokens): `r` +0.03, `y` +0.01, `o` +0.00
Undo `m` -> `r` on 576 line-edge words: used mid-line 56% as written, 76% after the swap (mean over other partners 11%).

### Start glyph (2862 line-edge tokens, 646 at stems; replication: gap vs line excess r +0.70, z 3.2)

| Glyph | Line edge excess | z | At stems excess | z |
|---|---:|---:|---:|---:|
| `y` | +0.122 | 21.9 | +0.091 | 6.6 |
| `s` | +0.092 | 20.4 | +0.044 | 5.7 |
| `ch` | -0.061 | -13.2 | +0.045 | 1.9 |
| `d` | +0.060 | 6.1 | +0.073 | 5.3 |
| `l` | -0.052 | -13.4 | -0.043 | -5.9 |
| `k` | -0.050 | -12.6 | -0.039 | -5.3 |
| `o` | +0.039 | 0.4 | +0.043 | -2.8 |
| `t` | +0.031 | 7.5 | -0.026 | -3.7 |
| `r` | -0.028 | -7.8 | -0.025 | -3.5 |
| `q` | +0.022 | -5.1 | -0.038 | -7.4 |
| `cth` | -0.019 | -4.7 | -0.009 | -0.3 |
| `a` | -0.019 | -6.5 | -0.012 | -1.6 |

`d` at the line start replaces (in-line starts of the same words, line-edge 542 vs in-line 2275 tokens): `l` +0.11, `k` +0.04, `p` +0.02
Undo `d` -> `l` on 599 line-edge words: used mid-line 82% as written, 80% after the swap (mean over other partners 34%).

`s` at the line start replaces (in-line starts of the same words, line-edge 360 vs in-line 437 tokens): `q` +0.07, `l` +0.03, `ch` +0.01
Undo `s` -> `q` on 390 line-edge words: used mid-line 72% as written, 55% after the swap (mean over other partners 36%).

`t` at the line start replaces (in-line starts of the same words, line-edge 188 vs in-line 480 tokens): `q` +0.07, `l` +0.05, `p` +0.01
Undo `t` -> `q` on 212 line-edge words: used mid-line 66% as written, 42% after the swap (mean over other partners 29%).

`y` at the line start replaces (in-line starts of the same words, line-edge 428 vs in-line 750 tokens): `k` +0.09, `l` +0.08, `d` +0.06
Undo `y` -> `k` on 534 line-edge words: used mid-line 58% as written, 31% after the swap (mean over other partners 16%).

- Rule, fixed before the run: a line-end form is a glyph with line-end excess >= 0.02 of tokens at z >= 5.0 (end side). Supported if at least one exists and the stem excess vector correlates with the line-end vector at z >= 3.0; refuted if none exists; else undecided. Pairings, the undo check and the start side are exploratory.
- Verdict: supported: line-end forms exist and recur before stems
