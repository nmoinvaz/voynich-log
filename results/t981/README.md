# T981: replay of T402

**supported.** T402 reproduces exactly on its own script and current data. The replayed
`t402.md` is byte-identical to `results/t402/t402.md`, and every number in F426 matches.
Full scope, no subset.

## Numbers

Logged values come from `results/t402/t402.md`; F426 repeats a subset of them, rounded the same way.

| Number | Logged | Replayed | Match |
|---|---:|---:|---|
| Voynich ZL A | .777 | .777 | yes |
| Voynich ZL B | .807 | .807 | yes |
| Voynich IT A | .770 | .770 | yes |
| Voynich IT B | .808 | .808 | yes |
| Greek | .522 | .522 | yes |
| Hebrew | .518 | .518 | yes |
| Latin | .338 | .338 | yes |
| Latin, dyslexic-style errors | .329 | .329 | yes |
| Timm & Schinner generator | .710 | .710 | yes |
| Naibbe verbose cipher | .740 | .740 | yes |
| Languages without final forms, count | 79 | 79 | yes |
| language median | .365 | .365 | yes |
| Malagasy | .579 | .579 | yes |
| Ewe-NT | .568 | .568 | yes |
| Cabecar-NT | .540 | .540 | yes |
| Lukpa-NT | .537 | .537 | yes |
| Aukan-NT | .527 | .527 | yes |
| Gibberish samples, count | 34 | 34 | yes |
| gibberish median | .295 | .295 | yes |
| DC_33 | .543 | .543 | yes |
| DC_11 | .416 | .416 | yes |
| DC_38 | .409 | .409 | yes |
| DC_42 | .407 | .407 | yes |
| DC_18 | .386 | .386 | yes |
| V | .777 | .777 | yes |
| Languages at or above V | 0 of 79 | 0 of 79 | yes |
| Gibberish at or above V | 0 of 34 | 0 of 34 | yes |
| Timm at or above V | 0 of 1 | 0 of 1 | yes |
| Naibbe at or above V | 0 of 1 | 0 of 1 | yes |
| Dyslexic Latin at or above V | 0 of 1 | 0 of 1 | yes |
| Sanity: final s as own symbol | +.095 | +.095 | yes |
| Positive control | pass | pass | yes |
| Sanity check | pass | pass | yes |
| Group rows (all five) | falls short | falls short | yes |

## Commands

From the worktree root, with `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1`.

| Command | Exit | Time |
|---|---:|---|
| `scripts/t402_end_lock.py` (full command in `plan.md`) | 0 | 98 s |
| `cmp results/t981/replay/t402.md results/t402/t402.md` | 0 | |
| `diff results/t981/replay/err.log results/t402/err.log` | 0 | |
| `scripts/t981_vitok.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible /private/tmp/claude-501/t981 ~/Source/voynich-log/dl /private/tmp/claude-501/t981/t402.md > results/t981/vitok.txt` | 0 | about 100 s |

`replay/run.log` equals `results/t402/run.log` apart from that file's final `exit 0` line.
`--with numpy` is the only added package. No old script was changed or patched.

## Disagreement with the text (post hoc)

The "79 alphabetic Bible languages" are 79 texts, not 79 languages. `scripts/t402_end_lock.py`
skips only T392's `SKIP` set, not its `-tok` files, so Vietnamese is counted twice
(`Vietnamese` .480, `Vietnamese-tok` .477). Without the duplicate there are 78, the median is
.364 instead of .365, and the maximum is unchanged at .579. No group call changes.
This affects the count in F426 and in `results/t402/t402.md`.

The docstring calls the panel "T392's selection". T392 also requires 80,000 words, not 40,000.
T402 states its own 40,000 threshold.
