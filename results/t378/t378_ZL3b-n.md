## T378: allograph detector (voynich_20261028/data/ZL3b-n.txt)

Minimal pairs of word types (>= 5 tokens) differing in one glyph; context similarity residual against all minimal pairs of similar frequency; glyph pairs with >= 10 minimal pairs.

| Text | Minimal pairs | Top glyph pairs: residual (pairs, z; positions first/inside/last) |
|---|---:|---|
| Latin in the Voynich's lines | 454 | `s`/`t` +0.129 (16, 4.9; 14/0/2); `a`/`o` +0.060 (25, 2.8; 1/10/14); `a`/`i` +0.030 (27, 1.5; 2/12/13); `i`/`o` +0.019 (40, 1.1; 0/19/21); `e`/`m` +0.033 (13, 1.1; 1/0/12); `a`/`u` +0.029 (16, 1.1; 1/15/0); `m`/`s` +0.017 (40, 1.0; 3/0/37); `e`/`s` +0.034 (10, 1.0; 2/0/8) |
| Latin, u written V at random | 718 | `V`/`u` +0.093 (184, 9.8; 12/168/4); `s`/`t` +0.071 (23, 2.6; 21/0/2); `a`/`o` +0.017 (24, 0.6; 1/8/15); `d`/`s` +0.015 (10, 0.4; 6/0/4); `d`/`m` +0.008 (11, 0.2; 8/0/3); `e`/`s` +0.004 (11, 0.1; 3/0/8); `a`/`u` -0.001 (11, -0.0; 1/10/0); `a`/`i` -0.003 (26, -0.1; 2/9/15) |
| Voynich A+B | 2586 | `k`/`t` +0.048 (128, 7.9; 29/97/2); `l`/`r` +0.035 (117, 5.5; 13/17/87); `ch`/`sh` +0.035 (101, 5.1; 60/41/0); `ckh`/`cth` +0.067 (18, 4.2; 7/11/0); `r`/`s` +0.027 (26, 2.0; 13/1/12); `ch`/`k` +0.019 (51, 1.9; 25/26/0); `ch`/`cth` +0.032 (16, 1.9; 15/1/0); `l`/`o` +0.021 (33, 1.8; 30/0/3) |
| Voynich A | 785 | `l`/`r` +0.038 (50, 3.9; 1/3/46); `k`/`t` +0.032 (47, 3.2; 11/36/0); `ch`/`cth` +0.056 (14, 3.0; 13/1/0); `l`/`m` +0.052 (11, 2.5; 0/0/11); `ch`/`d` +0.041 (13, 2.1; 12/1/0); `o`/`y` +0.018 (41, 1.6; 24/0/17); `m`/`r` +0.030 (11, 1.4; 0/0/11); `d`/`k` +0.019 (24, 1.3; 13/11/0) |
| Voynich B | 1535 | `k`/`t` +0.040 (82, 5.2; 18/64/0); `a`/`o` +0.030 (60, 3.3; 20/40/0); `l`/`r` +0.022 (81, 2.9; 12/14/55); `ch`/`sh` +0.024 (68, 2.9; 41/27/0); `d`/`y` +0.036 (20, 2.3; 9/0/11); `r`/`s` +0.035 (18, 2.1; 10/1/7); `k`/`l` +0.018 (27, 1.4; 10/16/1); `ckh`/`k` +0.025 (10, 1.1; 1/9/0) |

- Rule, fixed before the run: the planted u/V must be the top Latin pair with z >= 5.0. A Voynich A+B glyph pair is a free-variant candidate if z >= 6.9 (the larger of 5.0 and plain Latin's top pair + 2) and its mean residual is >= 0.5 of the planted pair's (+0.046). Positions, A and B rows are descriptive. High similarity can also mean inflections of one word; a candidate is not yet a merge.
- Verdict: supported: free-variant candidates k/t
