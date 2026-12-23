# T1472: T421c's IT2a B power gate across hash seeds

**Verdict by the frozen rule: supported.** IT2a B power is at least .80 in 9 of 10 seeds. Both B gates pass in 8 seeds, and B reads held across the page in 8 of those 8.

This is a replay and seed sweep of T421c's committed scripts, not an independent recount. Nothing was read or decoded.

Seed 0 run twice: byte-identical (all four output files).

## B by seed

| Seed | Shift ZL / IT | Power IT / ZL | Recheck IT / ZL | Gate IT / ZL | ZL X (z) | IT X (z) | B call |
|---|---|---|---|---|---|---|---|
| 0 | 0.200 / 0.200 | 1.00 / 1.00 | 0.870 / 0.810 | pass / pass | +0.189 (+2.90) | +0.166 (+2.58) | held across the page |
| 1 | 0.150 / 0.200 | 1.00 / 0.86 | 0.815 / 0.850 | pass / pass | +0.189 (+3.06) | +0.166 (+2.58) | held across the page |
| 2 | 0.150 / 0.150 | 0.82 / 0.90 | 0.820 / 0.850 | pass / pass | +0.189 (+3.06) | +0.166 (+2.62) | held across the page |
| 3 | 0.200 / 0.200 | 1.00 / 1.00 | 0.850 / 0.805 | pass / pass | +0.189 (+2.90) | +0.166 (+2.58) | held across the page |
| 4 | 0.200 / 0.150 | 0.84 / 1.00 | 0.860 / 0.870 | pass / pass | +0.189 (+2.90) | +0.166 (+2.56) | held across the page |
| 5 | 0.200 / 0.150 | 0.82 / 1.00 | 0.800 / 0.815 | pass / pass | +0.189 (+2.90) | +0.166 (+2.57) | held across the page |
| 6 | 0.200 / 0.150 | 0.78 / 1.00 | 0.855 / 0.835 | fail / pass | +0.189 (+2.90) | +0.166 (+2.56) | control-failed (ZL pass, IT2a fail) |
| 7 | 0.200 / 0.200 | 1.00 / 1.00 | 0.870 / 0.780 | pass / pass | +0.189 (+2.90) | +0.166 (+2.59) | held across the page |
| 8 | 0.150 / 0.200 | 0.94 / 0.78 | 0.805 / 0.825 | pass / fail | +0.189 (+3.06) | +0.166 (+2.59) | control-failed (ZL fail, IT2a pass) |
| 9 | 0.150 / 0.150 | 0.84 / 0.90 | 0.835 / 0.845 | pass / pass | +0.189 (+3.06) | +0.166 (+2.61) | held across the page |

Power is the positive share over 50 draws at the calibrated shift. The recheck is T421c2's 200 draws, which holds the shift at .15.

## A by seed (exploratory)

| Seed | Power IT / ZL | Gate IT / ZL | ZL X (z) | IT X (z) | A call |
|---|---|---|---|---|---|
| 0 | 0.72 / 0.76 | fail / fail | +0.326 (+1.40) | +0.217 (+0.66) | control-failed |
| 1 | 0.74 / 0.38 | fail / fail | +0.326 (+1.46) | +0.217 (+0.61) | control-failed |
| 2 | 0.34 / 0.32 | fail / fail | +0.326 (+1.46) | +0.217 (+0.65) | control-failed |
| 3 | 0.74 / 0.74 | fail / fail | +0.326 (+1.40) | +0.217 (+0.64) | control-failed |
| 4 | 0.28 / 0.74 | fail / fail | +0.326 (+1.40) | +0.217 (+0.59) | control-failed |
| 5 | 0.38 / 0.70 | fail / fail | +0.326 (+1.40) | +0.217 (+0.60) | control-failed |
| 6 | 0.44 / 0.66 | fail / fail | +0.326 (+1.41) | +0.217 (+0.61) | control-failed |
| 7 | 0.76 / 0.74 | fail / fail | +0.326 (+1.40) | +0.217 (+0.66) | control-failed |
| 8 | 0.68 / 0.42 | fail / fail | +0.326 (+1.46) | +0.217 (+0.62) | control-failed |
| 9 | 0.50 / 0.60 | fail / fail | +0.326 (+1.46) | +0.217 (+0.66) | control-failed |

A shares B's shift in each transcription. IT2a A power runs 0.28 to 0.76 and ZL A 0.32 to 0.76.

## Against the logged run

| Value | Logged | Seeds 0 to 9 |
|---|---|---|
| Shift ZL | 0.150 | 0.150 to 0.200 |
| Shift IT2a | 0.150 | 0.150 to 0.200 |
| IT2a B power | 0.78 | 0.78 to 1.00 |
| ZL B power | 0.84 | 0.78 to 1.00 |
| IT2a B recheck | 0.740 | 0.800 to 0.870 |
| ZL B recheck | 0.840 | 0.780 to 0.870 |
| ZL B z | +3.06 | +2.90 to +3.06 |
| IT2a B z | +2.60 | +2.56 to +2.62 |
| B call | control-failed | control-failed (ZL fail, IT2a pass) / control-failed (ZL pass, IT2a fail) / held across the page |

`checks.csv` lists every cell that differs from `results/t421c/t421c.md` or `results/t421c2/t421c2.md`, by seed, as file:line: 473 of 710 compared, 149 of them in the B controls, B results or verdict line.

## Unstated steps

| Step | Where | What this run did | Effect |
|---|---|---|---|
| Hash seed | `scripts/t421c_stroke_halves.py:97-108`; neither log records one | Seeds 0 to 9 | Negative-control assignments and plant signs iterate sets of page keys, so the source seed alone does not fix them. |
| Interpreter | `results/t421c/run.log` | CPython 3.14.7 | The logged version is not recorded. |
| Seed flag | Frozen rule | `-B -s`, not `-I -B` | `-I` and `-E` ignore PYTHONHASHSEED. |
| Arguments | `scripts/t421c_stroke_halves.py:30` | REPO is the voynich-research checkout; BIBLES, WORK and DL are `dl` | Only REPO is read by these two scripts. |
| Grid stop | `scripts/t421c_stroke_halves.py:121-126` | Left to the script | The shift follows 20 random draws per step and sets all later draws. |
| Recheck shift | `scripts/t421c2_power_check.py:14` | Left at .15 | The recheck does not follow the calibrated shift. |

## Limits

- Ten hash seeds with the source's own random seeds held fixed. This is not a sweep of the random seeds.
- The same code as the logged run, so a shared coding choice or error would not show.
- The logged run's hash seed is unknown. No seed from 0 to 9 gives its IT2a recheck of .740; all ten are higher (0.800 to 0.870). This run does not find why. Seeds beyond 9 were not tried.

## Replication

Commands and input hashes are in `plan.md`. Outputs are in `seed0` to `seed9` and `seed0_rerun`.
