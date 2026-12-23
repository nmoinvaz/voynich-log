# T1558: independent recount of T596

Verdict: **supported**. All 18 deciding rows match T596 to their last printed digit. The gate fails and the call is
control-failed, as reported. One phrase in F669 is wrong (see "Text slip"). No number changes.

## Deciding values

"Plan only" is the first pass, committed before any T596 code was read (`counts_plan.json`). "Recount" takes the
reviewed code's convention for the steps the report leaves open.

| Value | T596 | Recount | Plan only |
|---|---:|---:|---:|
| Unplanted split one-offs | 1,330 | 1,330 | 1,345 |
| Unplanted S | .220 | .220 | .221 |
| Unplanted E | .286 | .286 | .288 |
| Unplanted D | -.066 | -.066 | -.067 |
| Unplanted bootstrap SE | .023 | .023 | .024 |
| 5% split one-offs | 1,737 | 1,737 | 1,767 |
| 5% D | -.027 | -.027 | -.025 |
| 5% bootstrap SE | .022 | .022 | .020 |
| 2% planted-only D | -.115 | -.115 | -.144 |
| 5% planted-only D | -.096 | -.096 | -.079 |
| 2% shift / SE | 0.5 | 0.5 | 0.6 |
| 5% shift / SE | 1.7 | 1.7 | 1.8 |
| 5% joins that are one-offs, excess | .200 | .200 | .223 |
| 5% E | .287 | .287 | .286 |
| 5% other joins | 143 | 143 | 128 |
| 5% other joins, excess | .613 | .613 | .456 |
| Gate at 5% | fail | fail | fail |
| Verdict | control-failed | control-failed | control-failed |

`checks.csv` holds these and 70 further rows from `t596.json`. None fails. 60 of the 70 are equal within 1e-12, and the
other 10 are exact counts.

## The gate across planting draws

The gate rests on one planting draw. The recount repeated the plant with 200 other seeds (0 to 199), holding the SE at
its seed-5960 value.

| Dose | Shift / SE at seed 5960 | Mean | sd | Draws passing the 2 SE gate |
|---|---:|---:|---:|---:|
| 2% | 0.55 | 0.81 | 0.51 | 1.5% |
| 5% | 1.67 | 1.35 | 0.60 | 15% |

The logged draw sits half an sd above the mean, and most draws fail. About one draw in seven would have passed, and
T596 would then have gone on to measure the manuscript. The issue's rule judges a one-draw gate by its tolerance, so this does not
change the verdict.

The same spread makes the draw-based tolerances on planted rows wide. For example, 5% shift / SE has a tolerance of
3.46. The verdict does not lean on that width, since every deciding value also matches at printed precision.

## Text slip

`findings.csv:670` (F669) says "the 143 planted joins that recur carry .613". The 143 are the joins that are not split
one-offs. Only 106 of them recur.

| Other joins at 5% | Joins | Excess at the cut |
|---|---:|---:|
| Joined word seen twice or more | 106 | .860 |
| Joined word seen once, no longer split | 37 | .011 |
| All | 143 | .613 |

The 37 are one-offs with a part that fell below five uses once the joins were made. 94 of the 106 are neighbor pairs
that already stood together twice or more. So the direction of F669's explanation holds.

`results/t596/t596.md:38-39` explains the gap by the repeated pairs alone and does not mention the 37.

## Unstated steps

Each step was set back to the first-pass choice by itself (`unstated.csv`, `effects.json`). The reviewed values are
1,330 split one-offs, 12,503 positions, D -.0659 and a 5% shift of .039.

| Step the report leaves open | Reviewed code | Split one-offs | Positions | D | 5% shift |
|---|---|---:|---:|---:|---:|
| Rosettes sheet (marked B) | skipped | 1,335 | 12,522 | -.0639 | .015 |
| Words with `?` or `@nnn;` | dropped, neighbors paired | 1,339 | 12,497 | -.0684 | .020 |
| `<~>` | joins the two words | 1,331 | 12,507 | -.0656 | .012 |
| Drawing the join positions | `Random.sample` | 1,330 | 12,503 | -.0659 | .018 |
| Drawing the null shuffles | `Random.sample` | 1,330 | 12,503 | -.0657 | .038 |
| Order of the joins (exploratory only) | draw order | 1,330 | 12,503 | -.0659 | .039 |
| Joined word's glyphs | two lists end to end | 1,330 | 12,503 | -.0659 | .039 |

A change to the word list or the draw picks different joins, so those 5% shifts are mostly fresh planting draws. The
gate fails under each.

One effect of dropping words reaches the plan's own wording. `results/t596/plan.md:34` says E runs over "every real
space". 35 of the 12,503 pairs instead stand on either side of a dropped word. Without them E is .288 instead of .286,
and D is -.068 instead of -.066.

## Loader and data

T596's loader (`scripts/t130_133.py`, `scripts/vx.py`, `scripts/scorecard.py`) has not changed since before T596 ran.
There are no older-loader values to report beside these.

The recount read `dl/ivtff/ZL3b-n.txt` (sha256 `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`).

T596's code ran 200 null shuffles, 1,000 bootstrap samples of 20 shuffles each, and one planting draw per dose, as
the report says. By reading it, no value depends on set or dict order, so no hash-seed runs were made.

## Commands

Run from the worktree with python3.14, standard library only, one process at `nice -n 10`. `ZL` is
`~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`.

| Command | Runs | Exit | `cmp` |
|---|---|---|---|
| `python3.14 -I -B scripts/t1558_recount.py $ZL <scratch> --seeds 0` at commit `72fd4223` | 2 | 0, 0 | 0 |
| `python3.14 -I -B scripts/t1558_recount.py $ZL <scratch>` | 2 | 0, 0 | 0 |
| `python3.14 -I -B scripts/t1558_recount.py $ZL <scratch> --effects` | 2 | 0, 0 | 0 |
| `python3.14 -I -B scripts/t1558_checks.py results/t1558/counts.json results/t1558/effects.json . <out>` | 2 | 0, 0 | 0 |

The issue names surface-laptop-4 and Python 3.10. This run was on macOS with python3.14.

## Independence

The plan and the first-pass counts were committed and pushed before any t596, t594 or t592 script, import or log was
opened. No T596 code is remembered from earlier work.

Two one-line notes from earlier work were in view from the start: an earlier replay of T596 exists, and an inherited
line loader skips `fRos` and joins `<~>` words. The replay's notes were not opened. The first pass followed neither
loader note.

T596 imports, directly or through other scripts, these files already read in earlier work: `t442_ivtff`,
`t325_oddity_screen`, `t130_133`, `anomaly_map`, `mx`, `vx`, `scorecard` and `song_check`.
