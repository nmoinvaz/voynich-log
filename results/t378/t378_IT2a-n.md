## T378: allograph detector (voynich_20261028/data/IT2a-n.txt)

Minimal pairs of word types (>= 5 tokens) differing in one glyph; context similarity residual against all minimal pairs of similar frequency; glyph pairs with >= 10 minimal pairs.

| Text | Minimal pairs | Top glyph pairs: residual (pairs, z; positions first/inside/last) |
|---|---:|---|
| Latin in the Voynich's lines | 448 | `s`/`t` +0.141 (16, 5.2; 14/0/2); `i`/`o` +0.038 (39, 2.2; 0/19/20); `a`/`o` +0.038 (25, 1.8; 1/10/14); `m`/`s` +0.029 (40, 1.7; 3/0/37); `e`/`m` +0.041 (13, 1.4; 1/0/12); `a`/`u` +0.028 (16, 1.1; 1/15/0); `a`/`i` +0.019 (26, 0.9; 2/12/12); `e`/`s` +0.018 (10, 0.5; 2/0/8) |
| Latin, u written V at random | 711 | `V`/`u` +0.094 (184, 9.8; 12/168/4); `s`/`t` +0.079 (23, 2.9; 21/0/2); `a`/`u` +0.008 (11, 0.2; 1/10/0); `d`/`s` +0.008 (10, 0.2; 6/0/4); `a`/`o` -0.004 (24, -0.2; 1/8/15); `d`/`m` -0.008 (10, -0.2; 7/0/3); `e`/`s` -0.011 (11, -0.3; 3/0/8); `i`/`o` -0.006 (46, -0.3; 0/23/23) |
| Voynich A+B | 2634 | `k`/`t` +0.038 (130, 6.3; 32/97/1); `l`/`r` +0.034 (119, 5.3; 13/17/89); `ch`/`sh` +0.029 (104, 4.3; 62/42/0); `ckh`/`cth` +0.052 (23, 3.6; 7/16/0); `ch`/`cth` +0.040 (18, 2.5; 16/2/0); `l`/`o` +0.025 (35, 2.1; 32/0/3); `ckh`/`e` +0.038 (15, 2.1; 0/15/0); `d`/`y` +0.025 (28, 1.9; 13/0/15) |
| Voynich A | 835 | `l`/`r` +0.035 (51, 3.7; 1/4/46); `k`/`t` +0.029 (49, 3.0; 10/39/0); `ch`/`cth` +0.053 (14, 2.9; 14/0/0); `l`/`m` +0.039 (12, 2.0; 0/0/12); `ckh`/`cth` +0.031 (11, 1.5; 7/4/0); `ckh`/`k` +0.030 (11, 1.5; 6/5/0); `o`/`y` +0.012 (44, 1.2; 27/1/16); `ch`/`sh` +0.013 (33, 1.1; 27/6/0) |
| Voynich B | 1549 | `a`/`o` +0.037 (59, 4.0; 18/41/0); `k`/`t` +0.031 (84, 4.0; 18/66/0); `l`/`r` +0.030 (83, 3.9; 13/12/58); `ckh`/`cth` +0.058 (11, 2.7; 1/10/0); `ch`/`sh` +0.022 (69, 2.6; 42/27/0); `d`/`y` +0.041 (18, 2.5; 7/0/11); `r`/`s` +0.035 (20, 2.2; 11/1/8); `l`/`o` +0.019 (31, 1.5; 29/0/2) |

- Rule, fixed before the run: the planted u/V must be the top Latin pair with z >= 5.0. A Voynich A+B glyph pair is a free-variant candidate if z >= 7.2 (the larger of 5.0 and plain Latin's top pair + 2) and its mean residual is >= 0.5 of the planted pair's (+0.047). Positions, A and B rows are descriptive. High similarity can also mean inflections of one word; a candidate is not yet a merge.
- Verdict: refuted: no glyph pair behaves like the planted free variant
