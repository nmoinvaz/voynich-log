# T1253: replay of T378 (allograph detector)

**Verdict: supported.** 513 of 513 compared values are equal. 5 of 5 files are byte-identical. F387 keeps its own verdict (undecided).

## Commands

From the worktree root:

| Command | Exit |
|---|---:|
| `scripts/t1253_run.sh results/t1253/replay` | 0 |
| `python3.14 -I -B scripts/t378_allographs.py ... voynich_20261028/data/ZL3b-n.txt` | 0 |
| `python3.14 -I -B scripts/t378_allographs.py ... voynich_20261028/data/IT2a-n.txt` | 0 |
| `python3.14 -I -B scripts/t1253_compare.py` | 0 |
| `python3.14 -I -B scripts/t1253_graph.py` | 0 |

The full commands and input hashes are in [plan.md](plan.md). The replay took 2.8 s, with no subset and no patch.
Added: `scripts/t1253_run.sh`, `t1253_compare.py`, `t1253_compare_data.py`, `t1253_graph.py`. No solver is called.
Every compared value is also in [compare.csv](compare.csv).

## Files

| File | Byte-identical |
|---|---|
| `done.txt` | yes |
| `zl.log` | yes |
| `it.log` | yes |
| `t378_ZL3b-n.md` | yes |
| `t378_IT2a-n.md` | yes |

## F387's numbers

| Quantity | F387 | Replay | Same |
|---|---|---|---|
| top A+B pair, ZL / IT2a | k/t / k/t | k/t / k/t | yes |
| k/t z and bar, ZL | 7.9 vs 6.9 | 7.9 vs 6.9 | yes |
| k/t z and bar, IT2a | 6.3 vs 7.2 | 6.3 vs 7.2 | yes |
| k/t residual and bar, IT2a | .038 vs .047 | .038 vs .047 | yes |
| l/r z, ZL / IT2a | 5.5 / 5.3 | 5.5 / 5.3 | yes |
| ch/sh z, ZL / IT2a | 5.1 / 4.3 | 5.1 / 4.3 | yes |
| ZL A+B minimal pairs | 2,586 | 2,586 | yes |
| ZL k/t residual, pairs, z | .048, 128, z 7.9 | .048, 128, z 7.9 | yes |
| ZL k/t first/inside/last | 29/97/2 | 29/97/2 | yes |
| ZL l/r residual, pairs, z | .035, 117, z 5.5 | .035, 117, z 5.5 | yes |
| ZL l/r last | 87 | 87 | yes |
| ZL ch/sh residual, pairs, z | .035, 101, z 5.1 | .035, 101, z 5.1 | yes |
| ZL ckh/cth residual, pairs, z | .067, 18, z 4.2 | .067, 18, z 4.2 | yes |
| IT2a k/t residual, pairs, z | .038, 130, z 6.3 | .038, 130, z 6.3 | yes |
| ZL A: l/r, k/t z | 3.9, 3.2 | 3.9, 3.2 | yes |
| ZL B: k/t, a/o z | 5.2, 3.3 | 5.2, 3.3 | yes |
| IT2a B a/o z | 4.0 | 4.0 | yes |
| planted u/V top in Latin, z, residual (ZL) | V/u, 9.8, .093 | V/u, 9.8, .093 | yes |
| plain Latin top pair s/t z, ZL / IT2a | 4.9 / 5.2 | 4.9 / 5.2 | yes |

![z of the top A+B glyph pairs against the bar](t378_replay.svg)

## Wording in F387

The numbers reproduce. Two phrases say more than they show:

- "Share contexts most" ranks by z, not by mean residual. In ZL, `ckh`/`cth` has a higher residual than `k`/`t` (+0.067 vs +0.048). Plain Latin's `s`/`t` is higher too (+0.129). Within ZL, `k`/`t` leads `ckh`/`cth` on z because it has more pairs.
- `l`/`r` is called "almost all word-final". The share is 87 of 117 in ZL and 89 of 119 in IT2a.

## Every number: ZL3b-n

Cells are residual (pairs, z; first/inside/last).

| Text | Pair | T378 | Replay | Same |
|---|---|---|---|---|
| Latin in the Voynich's lines | minimal pairs | 454 | 454 | yes |
| Latin, u written V at random | minimal pairs | 718 | 718 | yes |
| Voynich A+B | minimal pairs | 2586 | 2586 | yes |
| Voynich A | minimal pairs | 785 | 785 | yes |
| Voynich B | minimal pairs | 1535 | 1535 | yes |
| Latin in the Voynich's lines | `s/t` | +0.129 (16, 4.9; 14/0/2) | +0.129 (16, 4.9; 14/0/2) | yes |
| Latin in the Voynich's lines | `a/o` | +0.060 (25, 2.8; 1/10/14) | +0.060 (25, 2.8; 1/10/14) | yes |
| Latin in the Voynich's lines | `a/i` | +0.030 (27, 1.5; 2/12/13) | +0.030 (27, 1.5; 2/12/13) | yes |
| Latin in the Voynich's lines | `i/o` | +0.019 (40, 1.1; 0/19/21) | +0.019 (40, 1.1; 0/19/21) | yes |
| Latin in the Voynich's lines | `e/m` | +0.033 (13, 1.1; 1/0/12) | +0.033 (13, 1.1; 1/0/12) | yes |
| Latin in the Voynich's lines | `a/u` | +0.029 (16, 1.1; 1/15/0) | +0.029 (16, 1.1; 1/15/0) | yes |
| Latin in the Voynich's lines | `m/s` | +0.017 (40, 1.0; 3/0/37) | +0.017 (40, 1.0; 3/0/37) | yes |
| Latin in the Voynich's lines | `e/s` | +0.034 (10, 1.0; 2/0/8) | +0.034 (10, 1.0; 2/0/8) | yes |
| Latin, u written V at random | `V/u` | +0.093 (184, 9.8; 12/168/4) | +0.093 (184, 9.8; 12/168/4) | yes |
| Latin, u written V at random | `s/t` | +0.071 (23, 2.6; 21/0/2) | +0.071 (23, 2.6; 21/0/2) | yes |
| Latin, u written V at random | `a/o` | +0.017 (24, 0.6; 1/8/15) | +0.017 (24, 0.6; 1/8/15) | yes |
| Latin, u written V at random | `d/s` | +0.015 (10, 0.4; 6/0/4) | +0.015 (10, 0.4; 6/0/4) | yes |
| Latin, u written V at random | `d/m` | +0.008 (11, 0.2; 8/0/3) | +0.008 (11, 0.2; 8/0/3) | yes |
| Latin, u written V at random | `e/s` | +0.004 (11, 0.1; 3/0/8) | +0.004 (11, 0.1; 3/0/8) | yes |
| Latin, u written V at random | `a/u` | -0.001 (11, -0.0; 1/10/0) | -0.001 (11, -0.0; 1/10/0) | yes |
| Latin, u written V at random | `a/i` | -0.003 (26, -0.1; 2/9/15) | -0.003 (26, -0.1; 2/9/15) | yes |
| Voynich A+B | `k/t` | +0.048 (128, 7.9; 29/97/2) | +0.048 (128, 7.9; 29/97/2) | yes |
| Voynich A+B | `l/r` | +0.035 (117, 5.5; 13/17/87) | +0.035 (117, 5.5; 13/17/87) | yes |
| Voynich A+B | `ch/sh` | +0.035 (101, 5.1; 60/41/0) | +0.035 (101, 5.1; 60/41/0) | yes |
| Voynich A+B | `ckh/cth` | +0.067 (18, 4.2; 7/11/0) | +0.067 (18, 4.2; 7/11/0) | yes |
| Voynich A+B | `r/s` | +0.027 (26, 2.0; 13/1/12) | +0.027 (26, 2.0; 13/1/12) | yes |
| Voynich A+B | `ch/k` | +0.019 (51, 1.9; 25/26/0) | +0.019 (51, 1.9; 25/26/0) | yes |
| Voynich A+B | `ch/cth` | +0.032 (16, 1.9; 15/1/0) | +0.032 (16, 1.9; 15/1/0) | yes |
| Voynich A+B | `l/o` | +0.021 (33, 1.8; 30/0/3) | +0.021 (33, 1.8; 30/0/3) | yes |
| Voynich A | `l/r` | +0.038 (50, 3.9; 1/3/46) | +0.038 (50, 3.9; 1/3/46) | yes |
| Voynich A | `k/t` | +0.032 (47, 3.2; 11/36/0) | +0.032 (47, 3.2; 11/36/0) | yes |
| Voynich A | `ch/cth` | +0.056 (14, 3.0; 13/1/0) | +0.056 (14, 3.0; 13/1/0) | yes |
| Voynich A | `l/m` | +0.052 (11, 2.5; 0/0/11) | +0.052 (11, 2.5; 0/0/11) | yes |
| Voynich A | `ch/d` | +0.041 (13, 2.1; 12/1/0) | +0.041 (13, 2.1; 12/1/0) | yes |
| Voynich A | `o/y` | +0.018 (41, 1.6; 24/0/17) | +0.018 (41, 1.6; 24/0/17) | yes |
| Voynich A | `m/r` | +0.030 (11, 1.4; 0/0/11) | +0.030 (11, 1.4; 0/0/11) | yes |
| Voynich A | `d/k` | +0.019 (24, 1.3; 13/11/0) | +0.019 (24, 1.3; 13/11/0) | yes |
| Voynich B | `k/t` | +0.040 (82, 5.2; 18/64/0) | +0.040 (82, 5.2; 18/64/0) | yes |
| Voynich B | `a/o` | +0.030 (60, 3.3; 20/40/0) | +0.030 (60, 3.3; 20/40/0) | yes |
| Voynich B | `l/r` | +0.022 (81, 2.9; 12/14/55) | +0.022 (81, 2.9; 12/14/55) | yes |
| Voynich B | `ch/sh` | +0.024 (68, 2.9; 41/27/0) | +0.024 (68, 2.9; 41/27/0) | yes |
| Voynich B | `d/y` | +0.036 (20, 2.3; 9/0/11) | +0.036 (20, 2.3; 9/0/11) | yes |
| Voynich B | `r/s` | +0.035 (18, 2.1; 10/1/7) | +0.035 (18, 2.1; 10/1/7) | yes |
| Voynich B | `k/l` | +0.018 (27, 1.4; 10/16/1) | +0.018 (27, 1.4; 10/16/1) | yes |
| Voynich B | `ckh/k` | +0.025 (10, 1.1; 1/9/0) | +0.025 (10, 1.1; 1/9/0) | yes |

Rule and verdict lines: equal. Verdict: supported: free-variant candidates k/t

## Every number: IT2a-n

Cells are residual (pairs, z; first/inside/last).

| Text | Pair | T378 | Replay | Same |
|---|---|---|---|---|
| Latin in the Voynich's lines | minimal pairs | 448 | 448 | yes |
| Latin, u written V at random | minimal pairs | 711 | 711 | yes |
| Voynich A+B | minimal pairs | 2634 | 2634 | yes |
| Voynich A | minimal pairs | 835 | 835 | yes |
| Voynich B | minimal pairs | 1549 | 1549 | yes |
| Latin in the Voynich's lines | `s/t` | +0.141 (16, 5.2; 14/0/2) | +0.141 (16, 5.2; 14/0/2) | yes |
| Latin in the Voynich's lines | `i/o` | +0.038 (39, 2.2; 0/19/20) | +0.038 (39, 2.2; 0/19/20) | yes |
| Latin in the Voynich's lines | `a/o` | +0.038 (25, 1.8; 1/10/14) | +0.038 (25, 1.8; 1/10/14) | yes |
| Latin in the Voynich's lines | `m/s` | +0.029 (40, 1.7; 3/0/37) | +0.029 (40, 1.7; 3/0/37) | yes |
| Latin in the Voynich's lines | `e/m` | +0.041 (13, 1.4; 1/0/12) | +0.041 (13, 1.4; 1/0/12) | yes |
| Latin in the Voynich's lines | `a/u` | +0.028 (16, 1.1; 1/15/0) | +0.028 (16, 1.1; 1/15/0) | yes |
| Latin in the Voynich's lines | `a/i` | +0.019 (26, 0.9; 2/12/12) | +0.019 (26, 0.9; 2/12/12) | yes |
| Latin in the Voynich's lines | `e/s` | +0.018 (10, 0.5; 2/0/8) | +0.018 (10, 0.5; 2/0/8) | yes |
| Latin, u written V at random | `V/u` | +0.094 (184, 9.8; 12/168/4) | +0.094 (184, 9.8; 12/168/4) | yes |
| Latin, u written V at random | `s/t` | +0.079 (23, 2.9; 21/0/2) | +0.079 (23, 2.9; 21/0/2) | yes |
| Latin, u written V at random | `a/u` | +0.008 (11, 0.2; 1/10/0) | +0.008 (11, 0.2; 1/10/0) | yes |
| Latin, u written V at random | `d/s` | +0.008 (10, 0.2; 6/0/4) | +0.008 (10, 0.2; 6/0/4) | yes |
| Latin, u written V at random | `a/o` | -0.004 (24, -0.2; 1/8/15) | -0.004 (24, -0.2; 1/8/15) | yes |
| Latin, u written V at random | `d/m` | -0.008 (10, -0.2; 7/0/3) | -0.008 (10, -0.2; 7/0/3) | yes |
| Latin, u written V at random | `e/s` | -0.011 (11, -0.3; 3/0/8) | -0.011 (11, -0.3; 3/0/8) | yes |
| Latin, u written V at random | `i/o` | -0.006 (46, -0.3; 0/23/23) | -0.006 (46, -0.3; 0/23/23) | yes |
| Voynich A+B | `k/t` | +0.038 (130, 6.3; 32/97/1) | +0.038 (130, 6.3; 32/97/1) | yes |
| Voynich A+B | `l/r` | +0.034 (119, 5.3; 13/17/89) | +0.034 (119, 5.3; 13/17/89) | yes |
| Voynich A+B | `ch/sh` | +0.029 (104, 4.3; 62/42/0) | +0.029 (104, 4.3; 62/42/0) | yes |
| Voynich A+B | `ckh/cth` | +0.052 (23, 3.6; 7/16/0) | +0.052 (23, 3.6; 7/16/0) | yes |
| Voynich A+B | `ch/cth` | +0.040 (18, 2.5; 16/2/0) | +0.040 (18, 2.5; 16/2/0) | yes |
| Voynich A+B | `l/o` | +0.025 (35, 2.1; 32/0/3) | +0.025 (35, 2.1; 32/0/3) | yes |
| Voynich A+B | `ckh/e` | +0.038 (15, 2.1; 0/15/0) | +0.038 (15, 2.1; 0/15/0) | yes |
| Voynich A+B | `d/y` | +0.025 (28, 1.9; 13/0/15) | +0.025 (28, 1.9; 13/0/15) | yes |
| Voynich A | `l/r` | +0.035 (51, 3.7; 1/4/46) | +0.035 (51, 3.7; 1/4/46) | yes |
| Voynich A | `k/t` | +0.029 (49, 3.0; 10/39/0) | +0.029 (49, 3.0; 10/39/0) | yes |
| Voynich A | `ch/cth` | +0.053 (14, 2.9; 14/0/0) | +0.053 (14, 2.9; 14/0/0) | yes |
| Voynich A | `l/m` | +0.039 (12, 2.0; 0/0/12) | +0.039 (12, 2.0; 0/0/12) | yes |
| Voynich A | `ckh/cth` | +0.031 (11, 1.5; 7/4/0) | +0.031 (11, 1.5; 7/4/0) | yes |
| Voynich A | `ckh/k` | +0.030 (11, 1.5; 6/5/0) | +0.030 (11, 1.5; 6/5/0) | yes |
| Voynich A | `o/y` | +0.012 (44, 1.2; 27/1/16) | +0.012 (44, 1.2; 27/1/16) | yes |
| Voynich A | `ch/sh` | +0.013 (33, 1.1; 27/6/0) | +0.013 (33, 1.1; 27/6/0) | yes |
| Voynich B | `a/o` | +0.037 (59, 4.0; 18/41/0) | +0.037 (59, 4.0; 18/41/0) | yes |
| Voynich B | `k/t` | +0.031 (84, 4.0; 18/66/0) | +0.031 (84, 4.0; 18/66/0) | yes |
| Voynich B | `l/r` | +0.030 (83, 3.9; 13/12/58) | +0.030 (83, 3.9; 13/12/58) | yes |
| Voynich B | `ckh/cth` | +0.058 (11, 2.7; 1/10/0) | +0.058 (11, 2.7; 1/10/0) | yes |
| Voynich B | `ch/sh` | +0.022 (69, 2.6; 42/27/0) | +0.022 (69, 2.6; 42/27/0) | yes |
| Voynich B | `d/y` | +0.041 (18, 2.5; 7/0/11) | +0.041 (18, 2.5; 7/0/11) | yes |
| Voynich B | `r/s` | +0.035 (20, 2.2; 11/1/8) | +0.035 (20, 2.2; 11/1/8) | yes |
| Voynich B | `l/o` | +0.019 (31, 1.5; 29/0/2) | +0.019 (31, 1.5; 29/0/2) | yes |

Rule and verdict lines: equal. Verdict: refuted: no glyph pair behaves like the planted free variant
