# T999: replay of T384

**Verdict: supported.** Every decisive number of F395, F396 and F397 reproduces. All six table files from
T384's committed scripts are byte-identical. Scope: full, no subset (see `plan.md`).

One file is not fully replayed. `fold_side_linelevel_ZL3b_failed.md` came from a `main` that was never
committed. `scripts/t999_fold_linelevel.py` rebuilds that call order around the committed `test`. Its pour
table, control counts and M1/M2 rows match exactly. Its seven last-glyph `z` values do not (below), so by the
plan that file counts as not replayable. No verdict or findings row uses those values.

## Byte comparison (`replay/` against `results/t384/`)

| File | Result |
|---|---|
| fold_side_ZL3b.md | identical |
| fold_side_IT2a.md | identical |
| memorized_ZL3b.md | identical |
| memorized_IT2a.md | identical |
| ring_junction_ZL3b.md | identical |
| ring_junction_ZL3b_exploratory.md | identical |
| ring_junction_IT2a.md | identical |
| fold_side_linelevel_ZL3b_failed.md | driver output: headings differ, 7 z values differ |

## Logged numbers

| Source | Quantity | Logged | Replayed | Match |
|---|---|---|---|---|
| F395 | line-level plain false alarms | 2/5 | 2/5 | yes |
| F395 | line-level planted detections | 3/5 | 3/5 | yes |
| F395 | M1 D, ZL / IT2a | +.013 / +.015 | +.013 / +.015 | yes |
| F395 | M1 z | 1.08 / 1.04 | 1.08 / 1.04 | yes |
| F395 | M1 95% interval, ZL | -.011 to +.037 | -.011 to +.037 | yes |
| F395 | M1 95% interval, IT2a | -.013 to +.043 | -.013 to +.043 | yes |
| F395 | leaves | 86 | 86 / 86 | yes |
| F395 | M2 shortening D | -.054 / -.014 | -.054 / -.014 | yes |
| F395 | raw m verso vs recto, ZL | .162 / .157 | .162 / .157 | yes |
| fold_side.md | raw m verso vs recto, IT2a | .172 / .168 | .172 / .168 | yes |
| fold_side.md | leaf-level false alarms, ZL / IT2a | 2/5, 1/5 | 2/5, 1/5 | yes |
| fold_side.md | planted +3.7 detected | 2/5, 5/5 | 2/5, 5/5 | yes |
| fold_side.md | planted +7.4 detected | 5/5, 5/5 | 5/5, 5/5 | yes |
| F396 | rho ZL A | 1.83 (1.11-4.72) | 1.83 (1.11-4.72) | yes |
| F396 | rho ZL B | 1.01 (.71-1.40) | 1.01 (.71-1.40) | yes |
| F396 | rho IT2a A | 1.07 (.64-2.35) | 1.07 (.64-2.35) | yes |
| F396 | rho IT2a B | .98 (.67-1.43) | .98 (.67-1.43) | yes |
| F396 | shares H/M/L range | .017-.042 | .017-.042 | yes |
| F396 | uniform surrogates | .67-1.43 | .67-1.43 | yes |
| F396 | exempt surrogates | -1.11 to -.60 | -1.11 to -.60 | yes |
| F397 | ratio IT2a | .86 (.62-1.20) | .86 (.62-1.20) | yes |
| F397 | ratio ZL (exploratory) | .95 (.74-1.27) | .95 (.74-1.27) | yes |
| F397 | ring pairs, IT2a / ZL | 1525 / 1552 | 1525 / 1552 | yes |
| F397 | straight pairs | 601 / 607 | 601 / 607 | yes |
| F397 | ring excess | .184 / .225 | .1842 / .2254 | yes |
| F397 | straight excess | .215 / .238 | .2149 / .2379 | yes |
| F397 | hand 2 ring ratio | .67-.68 | .67 / .68 | yes |
| F397 | positive control, ZL / IT2a | 9/10, 8/10 | 9/10, 8/10 | yes |
| F397 | negative control false alarms | 3/10, 1/10 | 3/10, 1/10 | yes |
| F397 | ZL plain split range | .69-1.56 | .69-1.56 | yes |

The other tables in `fold_side.md`, `memorized.md` and `ring_junction.md` repeat values from the identical files.

## Disagreements

Line-level file, last-glyph `z` (100 draws; D and raw shares match):

| Glyph | Logged | Replayed |
|---|---:|---:|
| y | -1.78 | -1.72 |
| n | 1.16 | 1.19 |
| l | -0.48 | -0.50 |
| r | -0.48 | -0.14 |
| s | 1.93 | 1.88 |
| m | 0.92 | 1.07 |
| o | 0.20 | 0.21 |

Logged at `results/t384/fold_side_linelevel_ZL3b_failed.md` lines 32-38, replayed at
`results/t999/replay/fold_side_linelevel_ZL3b_failed.md` lines 22-28. Likely cause: the lost `main` drew its
random numbers differently in that last table. Not tested.

Text: `memorized.md` says the surrogate means are "about 1.9 apart". From its own tables the gaps are 1.66
(ZL A), 2.02 (ZL B), 1.87 and 1.87 (IT2a). The control still passes in all four cells.

Not checked, since no script prints them: "rests seen 10-40 times" (`memorized.md`) and "a bootstrap over
15-20 pages" (`ring_junction.md`).

## Commands

From the worktree root, `scripts/t999_run.sh` (all 8 runs exit 0, 55 s wall). It runs, with `uv run --with numpy`
at nice 10, T384's three scripts with their own seeds and `scripts/t999_fold_linelevel.py`. No old script was
changed or copied. None uses a process pool.

Inputs: `~/Source/voynich-research` at 816e49d8, `~/Source/voynich-log/dl/bible/Latin.xml`
(sha256 5bba9f75c06858a2...). The transcription files were last changed at 57be53be (2026-10-29), before T384.
