# T1220: replay of T755

**Supported.** T755's scripts, run unchanged on the current data, give `gate.md`, `tables.md` and
the graph byte for byte. Every number logged in F846 matches. The result of T755 stays untestable.

[Plan](plan.md) · [Replayed gate](replay/gate.md) · [Replayed tables](replay/tables.md) · [Replayed graph](replay/t755.svg) · [Exit codes](replay/exit.tsv)

## Files

| File | sha256 (replay) | Same bytes as T755 |
|---|---|---|
| gate.md | `5641d59cfc9329fc65f87997e09238cdd7fc954c51917d87b8bf369a84113abe` | yes |
| tables.md | `1e6d5957d46ab82b5456c4c3721ea7893773c704ce8023a5cbc3f68f0f4fd2a9` | yes |
| t755.svg | `18c19c56da2b80483b5034321969258db9f8a88513069989ccfff25959da4005` | yes |

## Logged numbers

F846 rows come from `findings.csv`. Report rows come from T755's `README.md`.

| Number | Logged | Replay | Same |
|---|---|---|---|
| verdict rule: gate | untestable | untestable | yes |
| detections of 20, FG2a, CD2a | 8, 6 | 8, 6 | yes |
| informative strata | 32, 22 | 32, 22 | yes |
| FG2a joins at doubly marked | 67, 118, 57 | 67, 118, 57 | yes |
| CD2a joins at doubly marked | 46, 71, 65 | 46, 71, 65 | yes |
| strata behind the FG2a adjusted estimate | 1 | 1 | yes |
| FG2a draws without it | 742, 2,000 | 742, 2,000 | yes |
| CD2a strata in the MH denominator | 0 | 0 | yes |
| joins at unmarked, FG2a, CD2a (about %) | 61/5270; 39/3490; 1 | 61/5270; 39/3490; 1 | yes |
| report: FG2a gate row | 8, 16, 32, 26 | 8, 16, 32, 26 | yes |
| report: FG2a joins and adjusted odds | 67, 118, 61, 5,270, 79.60, 22.81, ∞ | 67, 118, 61, 5,270, 79.60, 22.81, ∞ | yes |
| report: FG2a alignment row | 4,119, 3,962, 3,024, 1,241, 964, 951 | 4,119, 3,962, 3,024, 1,241, 964, 951 | yes |
| report: CD2a gate row | 6, 16, 22, 20 | 6, 16, 22, 20 | yes |
| report: CD2a joins and adjusted odds | 46, 71, 39, 3,490, ∞, ∞, ∞ | 46, 71, 39, 3,490, ∞, ∞, ∞ | yes |
| report: CD2a alignment row | 4,119, 2,175, 1,497, 863, 675, 671 | 4,119, 2,175, 1,497, 863, 675, 671 | yes |
| report: draws without the FG2a stratum | 742, 2,000 | 742, 2,000 | yes |
| report: GC-only informative pages | two | two | yes |
| report: o-gallows informative pages | one, two | one, two | yes |

## Commands

All ran through `sh scripts/t1220_run.sh`; the [plan](plan.md) gives the arguments.
The seven deliberate errors are meant to fail.

| Step | Exit | Last error line |
|---|---:|---|
| control | 0 |  |
| report | 0 |  |
| graph | 0 |  |
| mutate-unit | 1 | ValueError: native compound units |
| mutate-cut | 1 | ValueError: shared mark groups |
| mutate-plant | 1 | ValueError: conditional probability |
| mutate-page | 1 | ValueError: bootstrap page weights |
| mutate-odds | 1 | ValueError: known odds |
| mutate-edge | 1 | ValueError: decision cutoffs |
| mutate-freeze | 1 | ValueError: gate changed |

Then `python3.14 -I -B scripts/t1220_compare.py` wrote this file.

## Notes

- `scripts/t1220_graph.py` is `t755_graph.py` with its folder changed to `results/t1220/replay`.
- Python 3.14.10 with NumPy 2.5.5 through `uv`. T755's virtualenv is not on this machine.
- No script calls the solver. It was built at solver commit 73d38a1c.
- The freeze commits F846 names, 78e85935 and a033df01, are not ancestors of `origin/main`.
  `origin/agent/t755-old-readers` holds them. `gate.md` at a033df01 equals the committed one.

## Every table value

652 cells in 68 rows of `gate.md` and `tables.md`; 0 differ.

| Table | T755 values | Replay same |
|---|---|---|
| Older alignments | FG2a · All · 4119 · 3962 · 3024 · 1241 · 0.301287 · 0.410384 · 964 · 951 · 5696 | yes |
| Older alignments | FG2a · A · 1557 · 1510 · 968 · 586 · 0.376365 · 0.605372 · 476 · 471 · 2149 | yes |
| Older alignments | FG2a · B · 2467 · 2409 · 2026 · 644 · 0.261046 · 0.317868 · 482 · 474 · 3504 | yes |
| Older alignments | FG2a · Other · 95 · 43 · 30 · 11 · 0.115789 · 0.366667 · 6 · 6 · 43 | yes |
| Older alignments | CD2a · All · 4119 · 2175 · 1497 · 863 · 0.209517 · 0.576486 · 675 · 671 · 3749 | yes |
| Older alignments | CD2a · A · 1557 · 1108 · 657 · 425 · 0.272961 · 0.646880 · 349 · 345 · 1467 | yes |
| Older alignments | CD2a · B · 2467 · 1067 · 840 · 438 · 0.177544 · 0.521429 · 326 · 326 · 2282 | yes |
| Older alignments | CD2a · Other · 95 · 0 · 0 · 0 · 0.000000 · — · 0 · 0 · 0 | yes |
| Both versus neither margins | FG2a · 5388 · 118 · 5270 · 128 · 179 · 2339 · 63 · 32 · 26 | yes |
| Both versus neither margins | CD2a · 3561 · 71 · 3490 · 85 · 124 · 1470 · 40 · 22 · 20 | yes |
| Synthetic odds of two | FG2a · 1 · 51 · 47.350433 · 1.766915 · 0.810320 · 3.847304 · 0 · no | yes |
| Synthetic odds of two | FG2a · 2 · 51 · 47.350433 · 1.669645 · 0.766375 · 3.668457 · 0 · no | yes |
| Synthetic odds of two | FG2a · 3 · 55 · 47.350433 · 3.288851 · 1.416940 · 9.047335 · 0 · yes | yes |
| Synthetic odds of two | FG2a · 4 · 49 · 47.350433 · 1.284387 · 0.575526 · 2.772086 · 0 · no | yes |
| Synthetic odds of two | FG2a · 5 · 51 · 47.350433 · 1.703935 · 0.740946 · 3.758303 · 0 · no | yes |
| Synthetic odds of two | FG2a · 6 · 51 · 47.350433 · 1.726392 · 0.728945 · 3.677780 · 0 · no | yes |
| Synthetic odds of two | FG2a · 7 · 47 · 47.350433 · 0.947108 · 0.406677 · 2.138750 · 0 · no | yes |
| Synthetic odds of two | FG2a · 8 · 52 · 47.350433 · 2.070811 · 1.024017 · 4.349944 · 0 · yes | yes |
| Synthetic odds of two | FG2a · 9 · 59 · 47.350433 · 5.956350 · 2.502344 · 23.793419 · 0 · yes | yes |
| Synthetic odds of two | FG2a · 10 · 54 · 47.350433 · 2.945968 · 1.398395 · 6.549167 · 0 · yes | yes |
| Synthetic odds of two | FG2a · 11 · 52 · 47.350433 · 2.138549 · 0.869219 · 4.998773 · 0 · no | yes |
| Synthetic odds of two | FG2a · 12 · 53 · 47.350433 · 2.162758 · 0.989540 · 5.102593 · 0 · no | yes |
| Synthetic odds of two | FG2a · 13 · 48 · 47.350433 · 1.099153 · 0.477128 · 2.270842 · 0 · no | yes |
| Synthetic odds of two | FG2a · 14 · 49 · 47.350433 · 1.285677 · 0.513143 · 2.748394 · 0 · no | yes |
| Synthetic odds of two | FG2a · 15 · 53 · 47.350433 · 2.264706 · 1.043417 · 5.233028 · 0 · yes | yes |
| Synthetic odds of two | FG2a · 16 · 50 · 47.350433 · 1.416212 · 0.651021 · 3.106591 · 0 · no | yes |
| Synthetic odds of two | FG2a · 17 · 56 · 47.350433 · 3.465131 · 1.653530 · 8.882646 · 0 · yes | yes |
| Synthetic odds of two | FG2a · 18 · 50 · 47.350433 · 1.479522 · 0.654379 · 3.130711 · 0 · no | yes |
| Synthetic odds of two | FG2a · 19 · 55 · 47.350433 · 2.965409 · 1.331029 · 8.067326 · 0 · yes | yes |
| Synthetic odds of two | FG2a · 20 · 55 · 47.350433 · 2.944591 · 1.316431 · 6.911101 · 0 · yes | yes |
| Synthetic odds of two | CD2a · 1 · 35 · 31.162637 · 2.647429 · 0.956647 · 7.391877 · 0 · no | yes |
| Synthetic odds of two | CD2a · 2 · 36 · 31.162637 · 2.853214 · 1.024520 · 9.468560 · 0 · yes | yes |
| Synthetic odds of two | CD2a · 3 · 35 · 31.162637 · 2.845503 · 1.008319 · 8.601837 · 0 · yes | yes |
| Synthetic odds of two | CD2a · 4 · 32 · 31.162637 · 1.239522 · 0.359087 · 3.649161 · 0 · no | yes |
| Synthetic odds of two | CD2a · 5 · 32 · 31.162637 · 1.222125 · 0.387534 · 3.057183 · 0 · no | yes |
| Synthetic odds of two | CD2a · 6 · 34 · 31.162637 · 1.977352 · 0.706734 · 5.438212 · 0 · no | yes |
| Synthetic odds of two | CD2a · 7 · 38 · 31.162637 · 5.096565 · 2.031788 · 16.464478 · 0 · yes | yes |
| Synthetic odds of two | CD2a · 8 · 33 · 31.162637 · 1.584037 · 0.543586 · 4.045389 · 0 · no | yes |
| Synthetic odds of two | CD2a · 9 · 32 · 31.162637 · 1.211314 · 0.392430 · 3.221788 · 0 · no | yes |
| Synthetic odds of two | CD2a · 10 · 33 · 31.162637 · 1.433704 · 0.505431 · 3.914898 · 0 · no | yes |
| Synthetic odds of two | CD2a · 11 · 36 · 31.162637 · 2.985417 · 1.233566 · 9.817299 · 0 · yes | yes |
| Synthetic odds of two | CD2a · 12 · 36 · 31.162637 · 2.691667 · 1.014988 · 7.756457 · 0 · yes | yes |
| Synthetic odds of two | CD2a · 13 · 32 · 31.162637 · 1.262789 · 0.325262 · 3.531719 · 0 · no | yes |
| Synthetic odds of two | CD2a · 14 · 36 · 31.162637 · 2.606960 · 0.999514 · 8.418732 · 0 · no | yes |
| Synthetic odds of two | CD2a · 15 · 33 · 31.162637 · 1.551876 · 0.583309 · 4.348665 · 0 · no | yes |
| Synthetic odds of two | CD2a · 16 · 32 · 31.162637 · 1.221748 · 0.366562 · 3.507852 · 0 · no | yes |
| Synthetic odds of two | CD2a · 17 · 41 · 31.162637 · 10.676094 · 3.584820 · 71.144176 · 0 · yes | yes |
| Synthetic odds of two | CD2a · 18 · 34 · 31.162637 · 1.833755 · 0.642133 · 4.949109 · 0 · no | yes |
| Synthetic odds of two | CD2a · 19 · 33 · 31.162637 · 1.649404 · 0.537332 · 5.788654 · 0 · no | yes |
| Synthetic odds of two | CD2a · 20 · 31 · 31.162637 · 0.954562 · 0.308694 · 2.475317 · 0 · no | yes |
| Power check | FG2a · 8 · 16 · fail | yes |
| Power check | CD2a · 6 · 16 · fail | yes |
| Older joins | FG2a · Both · 67 · 118 · 0.567797 · 61 · 5270 · 0.011575 · 79.598268 · 22.810296 · ∞ · 0 | yes |
| Older joins | CD2a · Both · 46 · 71 · 0.647887 · 39 · 3490 · 0.011175 · ∞ · ∞ · ∞ · 0 | yes |
| Older joins | FG2a · ZL-only · 100 · 286 · 0.349650 · 61 · 5270 · 0.011575 · 26.589096 · 10.389840 · 148.491079 · 0 | yes |
| Older joins | CD2a · ZL-only · 85 · 172 · 0.494186 · 39 · 3490 · 0.011175 · 29.539759 · 14.099204 · 226.366504 · 0 | yes |
| Older joins | FG2a · GC-only · 4 · 22 · 0.181818 · 61 · 5270 · 0.011575 · ∞ · ∞ · ∞ · 242 | yes |
| Older joins | CD2a · GC-only · 3 · 16 · 0.187500 · 39 · 3490 · 0.011175 · ∞ · ∞ · ∞ · 283 | yes |
| Older joins | FG2a · o-gallows · 6 · 10 · 0.600000 · 3 · 28 · 0.107143 · ∞ · ∞ · ∞ · 747 | yes |
| Older joins | CD2a · o-gallows · 5 · 5 · 1.000000 · 2 · 20 · 0.100000 · ∞ · ∞ · ∞ · 252 | yes |
| Support | FG2a · Both · 179 · 2339 · 63 · 32 · 26 · 31 · 1 · 742 | yes |
| Support | CD2a · Both · 124 · 1470 · 40 · 22 · 20 · 22 · 0 · 2000 | yes |
| Support | FG2a · ZL-only · 179 · 2389 · 150 · 48 · 37 · 44 · 4 · 29 | yes |
| Support | CD2a · ZL-only · 124 · 1495 · 88 · 45 · 25 · 41 · 4 · 21 | yes |
| Support | FG2a · GC-only · 179 · 2299 · 11 · 2 · 2 · 2 · 0 · 1758 | yes |
| Support | CD2a · GC-only · 124 · 1447 · 8 · 2 · 2 · 2 · 0 · 1717 | yes |
| Support | FG2a · o-gallows · 28 · 28 · 4 · 1 · 1 · 1 · 0 · 1253 | yes |
| Support | CD2a · o-gallows · 18 · 18 · 2 · 2 · 2 · 2 · 0 · 1748 | yes |
