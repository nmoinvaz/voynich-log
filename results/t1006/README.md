# supported: T632 reproduces (T1006, #609)

Both replay outputs are byte-identical to `results/t632/t632.md`
(sha256 `88fe1ac80364e0da6c709a6ea92e2f65dbc2b869da79e8898796acafb615fff5`).
Full replay, no subset, per [plan.md](plan.md). No path fix, wrapper or patched copy.

## Compared numbers

Logged values are from F708 and T632's README. Replayed values are from `t632.md` here.
All other table cells are covered by the byte comparison.

| Number | Logged | Replayed | Match |
|---|---|---|---|
| Whole result file, both runs | t632.md | identical bytes | yes |
| Shares on ZL's side of expectation | 12 of 12 | 12 of 12 | yes |
| Largest IT2a change from ZL (bar 20%) | within 8% | 7.68% (t, All, A) | yes |
| y, later lines, IT2a, A / B | 37.1% / 42.8% | 37.099% / 42.787% | yes |
| Expected for the same, A / B | 15.4% / 12.0% | 15.440% / 12.045% | yes |
| y, first lines, ZL A / IT2a A / expected | 3.37% / 6.32% / 12.24% | 3.371% / 6.316% / 12.236% | yes |
| y, first lines, ZL B / IT2a B / expected | 4.69% / 4.69% / 10.43% | 4.688% / 4.688% / 10.433% | yes |
| y, later lines, ZL A / B | 37.07% / 41.35% | 37.073% / 41.351% | yes |
| t, first lines, IT2a, A / B | 65% / 60% | 65.169% / 59.893% | yes |
| z, later lines, y, IT2a, A / B | +15.6 / +28.9 | +15.63 / +28.94 | yes |
| z, later lines, t, IT2a, A / B | +7.9 / +15.0 | +7.85 / +14.97 | yes |
| z, later lines, ch, IT2a, A / B | -14.9 / -17.1 | -14.90 / -17.08 | yes |
| Largest gap from T611's simulated means | within .36% | .3585% (B, All, t) | yes |
| Lines checked by enumeration, ZL / IT2a | 1,876 / 1,873, all match | 1,876 / 1,873, all match | yes |
| Orders checked, ZL / IT2a | 20,944,853 / 20,026,079 | 20,944,853 / 20,026,079 | yes |
| Fixed comparisons | Replicated | Replicated | yes |
| Dropped toy hit | halts | exit 1 | yes |

## Commands

From the worktree root, one process at nice -n 10.

| Command | Exit |
|---|---:|
| `python3 -I -B scripts/t632_shares.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl > results/t1006/t632.md` | 0 |
| Same arguments through `uv run -q --no-project --with numpy python -I -B`, to `results/t1006/t632_uv.md` | 0 |
| First command with `--mutate=drop` (`ValueError: enumerated moments differ`) | 1 |
| `cmp results/t632/t632.md results/t1006/t632.md` | 0 |
| `cmp results/t632/t632.md results/t1006/t632_uv.md` | 0 |

Python 3.14.5 (system) and 3.14.7 (uv). voynich-research at `816e49d8`.
Each run took under 20 seconds.

Nothing disagrees with the logged text. A replay on the same inputs shows the numbers
reproduce. It does not add a new test of the line-start claim.
