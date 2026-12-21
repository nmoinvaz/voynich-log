## T375: line-end letter forms (voynich_20261028/data/ZL3b-n.txt)

Excess = observed minus expected from in-line use given the rest of the word, share of the position's tokens; z against shuffling positions within each head (500 draws). Paragraph edges left out.

### End glyph (2581 line-edge tokens, 577 at stems; replication: gap vs line excess r +0.74, z 4.2)

| Glyph | Line edge excess | z | At stems excess | z |
|---|---:|---:|---:|---:|
| `m` | +0.152 | 36.2 | +0.007 | 2.6 |
| `y` | +0.148 | 3.9 | +0.180 | 2.7 |
| `r` | -0.088 | -16.8 | -0.054 | -5.8 |
| `n` | +0.033 | 4.0 | +0.035 | 3.1 |
| `l` | -0.024 | -7.6 | +0.021 | 0.1 |
| `o` | -0.024 | -6.7 | -0.029 | -4.2 |
| `e` | -0.014 | -2.2 | -0.014 | -1.3 |
| `k` | -0.014 | -2.2 | -0.008 | 1.2 |
| `sh` | -0.013 | -1.9 | -0.013 | -0.9 |
| `a` | -0.013 | -1.1 | -0.014 | -1.1 |
| `p` | -0.013 | -1.7 | -0.013 | -0.8 |
| `ch` | -0.013 | -1.2 | -0.011 | 0.7 |

`m` at the line end replaces (in-line endings of the same words, line-edge 449 vs in-line 209 tokens): `r` +0.03, `o` +0.00, `sh` +0.00
Undo `m` -> `r` on 543 line-edge words: used mid-line 56% as written, 77% after the swap (mean over other partners 10%).

### Start glyph (2840 line-edge tokens, 603 at stems; replication: gap vs line excess r +0.72, z 3.7)

| Glyph | Line edge excess | z | At stems excess | z |
|---|---:|---:|---:|---:|
| `y` | +0.121 | 22.6 | +0.091 | 6.7 |
| `s` | +0.093 | 23.9 | +0.054 | 6.9 |
| `ch` | -0.059 | -13.0 | +0.035 | 1.1 |
| `d` | +0.058 | 5.8 | +0.065 | 4.9 |
| `k` | -0.053 | -13.9 | -0.042 | -5.2 |
| `l` | -0.049 | -13.0 | -0.042 | -5.7 |
| `o` | +0.037 | -0.2 | +0.051 | -2.0 |
| `t` | +0.032 | 7.4 | -0.027 | -3.7 |
| `r` | -0.028 | -8.2 | -0.023 | -3.3 |
| `q` | +0.025 | -3.9 | -0.041 | -7.4 |
| `cth` | -0.019 | -4.5 | -0.011 | -0.8 |
| `a` | -0.018 | -5.9 | -0.012 | -1.5 |

`d` at the line start replaces (in-line starts of the same words, line-edge 541 vs in-line 2217 tokens): `l` +0.11, `k` +0.04, `p` +0.03
Undo `d` -> `l` on 604 line-edge words: used mid-line 83% as written, 79% after the swap (mean over other partners 33%).

`s` at the line start replaces (in-line starts of the same words, line-edge 349 vs in-line 362 tokens): `q` +0.05, `l` +0.03, `ch` +0.02
Undo `s` -> `q` on 386 line-edge words: used mid-line 70% as written, 60% after the swap (mean over other partners 35%).

`t` at the line start replaces (in-line starts of the same words, line-edge 190 vs in-line 503 tokens): `q` +0.06, `l` +0.05, `p` +0.01
Undo `t` -> `q` on 217 line-edge words: used mid-line 65% as written, 46% after the swap (mean over other partners 28%).

`y` at the line start replaces (in-line starts of the same words, line-edge 414 vs in-line 697 tokens): `k` +0.08, `l` +0.07, `d` +0.06
Undo `y` -> `k` on 515 line-edge words: used mid-line 55% as written, 31% after the swap (mean over other partners 15%).

- Rule, fixed before the run: a line-end form is a glyph with line-end excess >= 0.02 of tokens at z >= 5.0 (end side). Supported if at least one exists and the stem excess vector correlates with the line-end vector at z >= 3.0; refuted if none exists; else undecided. Pairings, the undo check and the start side are exploratory.
- Verdict: supported: line-end forms exist and recur before stems
