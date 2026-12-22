# T973: replay of T335

**supported.** Both layouts rerun with the committed script give output files byte-identical to the logged ones, so every number in
`results/t335.md` and F330 that T335 produced reproduces. F330's own verdict on T335 (refuted) is unchanged.

Full replay, no subset. Old scripts unchanged; no sed-patched copies.

## Numbers

| Quantity | Logged A | Replayed A | Logged B | Replayed B | Match |
|---|---:|---:|---:|---:|---|
| first glyphs / spellings / units | 27 / 3198 / 435 | 27 / 3198 / 435 | 24 / 4757 / 427 | 24 / 4757 / 427 | yes |
| first glyphs per unit (F330: ~17) | 16.9 | 16.9 | 16.8 | 16.8 | yes |
| gamma, sigma, lam, phi, mu | 1, 3, 1.15, 1, 1 | same | 1, 3, 1.3, .05, 1 | same | yes |
| English control z, recovered beta | 36.3, 1 | 36.3, 1 | 100.9, 1 | 100.9, 1 | yes |
| junction z, beta 0 / .5 / 1 / 1.5 / 2 | -0.0 / 11.8 / 31.7 / 62.9 / 74.0 | same | -1.5 / 48.2 / 94.8 / 149.8 / 191.9 | same | yes |
| Voynich junction z, fitted beta | 33.7, 1 | 33.7, 1 | 91.1, 1 | 91.1, 1 | yes |
| scorecard misses, mean (seeds 7-11) | 5.8 (5,6,5,7,6) | 5.8 (5,6,5,7,6) | 5.6 (6,5,6,5,6) | 5.6 (6,5,6,5,6) | yes |
| oddity misses, mean | 1.4 (0,2,1,2,2) | 1.4 (0,2,1,2,2) | 3.0 (2,3,4,2,4) | 3.0 (2,3,4,2,4) | yes |
| decode rate | 1.000 | 1.000 | 1.000 | 1.000 | yes |
| end -> F given rest, model (Voynich) | 5.93 (6.04) | 5.93 (6.04) | 12.36 (11.79) | 12.36 (11.79) | yes |
| end -> rest given F, model (Voynich) | 1.65 (3.03) | 1.65 (3.03) | 3.65 (5.12) | 3.65 (5.12) | yes |
| end -> core given F, model (Voynich) | 2.12 (2.61) | 2.12 (2.61) | 3.37 (5.70) | 3.37 (5.70) | yes |
| ending agreement given F, model (Voynich) | 0.02 (1.88) | 0.02 (1.88) | -0.05 (3.57) | -0.05 (3.57) | yes |
| repeat_word, model (Voynich) | 0.91 (0.94) | 0.91 (0.94) | 0.68 (0.88) | 0.68 (0.88) | yes |
| margin, model (Voynich) | 18.14 (15.07) | 18.14 (15.07) | 15.98 (11.43) | 15.98 (11.43) | yes |

The other table columns (junction, junction_same, break_junction, margin_same, opening key, first glyphs per rest) and every per-seed
value in the logs are covered by the byte comparison.

F330 also quotes T334's B value 28.4. T335's script does not compute it, so it was not rerun; it agrees with `results/t334.md` (28.42).

## Byte comparison

`cmp` against the logged file, all identical. `results/t335.md` equals `t335_A.md` followed by `t335_B.md`.

| File | SHA-256, first 16 |
|---|---|
| `t335_A.md` | bf6d662180b363c8 |
| `t335_B.md` | cf6a562318288cac |
| `t335_A.log` | 4da859b55e9af090 |
| `t335_B.log` | e2167ca933440efc |

## Commands

`R=~/Source/voynich-research` (revision 816e49d8), `DL=~/Source/voynich-log/dl`, `W=` the worktree. uv 0.12.19, Python 3.14.7,
`--with numpy`, macOS 27.0.1.

| Command | Exit |
|---|---:|
| `nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t973_time.py $R $DL/bible $W/work $DL A` | 0 |
| `gtimeout 1800 nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t335_left_to_right.py $R $DL/bible $W/work $DL A > results/t973/run/t335_A.md 2> results/t973/run/t335_A.log` | 0 |
| the same with `B` | 0 |
| `cmp results/t335_$f results/t973/run/t335_$f` for the four files | 0 |

## Notes on the text

- No number disagrees.
- F330 says the join measures are "all near the Voynich in A and B". The numbers reproduce, but "near" is loose for end -> rest given F in A
  (1.65 vs 3.03) and end -> core given F in B (3.37 vs 5.70).
- F330's "halves/types in A": `types` is missed in 5 of 5 seeds, `halves` in 3 of 5.
- The old run's command line was not logged. The arguments used here follow the script's usage line, and the identical output confirms them.
