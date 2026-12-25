# T475: religious and formula cribs under the word-halves model

Issue #91. Plan: [plan.md](plan.md), committed before any solve.

## Verdict: control-failed

The positive control missed its bar, so the manuscript was not scored and no Voynich value exists. This says nothing for or against the
hypothesis. No bar was changed after a value was seen.

## Deciding values

| Check | Bar | Value | Result |
|---|---|---|---|
| True crib found (z >= 3.5) at 9 planted places | >= 7 of 9 | 6 of 9 | fail |
| Scrambled crib found at 9 planted places | <= 1 of 9 | 0 of 9 | pass |
| Manuscript places at z >= 3.5 | not scored | not scored | n/a |

Each variant has 30 decoy pages (decoy mean and sd below). z = (score - decoy mean) / decoy sd; score is the solver's best per-n-gram
log-probability with the crib pinned. Settings: Rust solver `73d38a1c`, order 5, 128 restarts x 1,000,000 moves, units seen 5+ times,
`PYTHONHASHSEED=0`.

### True crib (decoy mean -3.1991, sd 0.0892)

| Page | Pins | Conflicts | Score | z | Found |
|---:|---:|---:|---:|---:|---|
| 13 | 17 | 0 | -2.7872 | 4.62 | yes |
| 19 | 15 | 0 | -2.7872 | 4.62 | yes |
| 39 | 18 | 0 | -3.0914 | 1.21 | no |
| 43 | 16 | 0 | -2.7872 | 4.62 | yes |
| 48 | 18 | 0 | -3.0879 | 1.25 | no |
| 49 | 17 | 0 | -2.7892 | 4.60 | yes |
| 52 | 16 | 0 | -2.8503 | 3.91 | yes |
| 66 | 16 | 2 | none | inconsistent | no |
| 86 | 18 | 0 | -2.7872 | 4.62 | yes |

### Scrambled crib (decoy mean -3.2090, sd 0.0797)

Pages 13, 39, 43, 48, 49, 66 and 86 score z -1.97, -0.69, 0.52, 0.64, 0.01, -0.77 and -0.43. Pages 19 and 52 are inconsistent. None is found.

Graph: [t475_control_z.svg](t475_control_z.svg).

## The misses

- Page 66 is inconsistent: the blind mdl segmentation gave one unit type two different letters of the crib, twice. The plan counts that as a miss, as T363 did.
- Pages 39 and 48 held all 18 pins with no conflict but the solver did not recover the rest of the key (score -3.09, against -2.787 where it did). Four places reach the identical score -2.7872, the true key.
- The solved text at the six found places reads Latin after the crib, for example `innominedominiamen` then `etvetutaepriusarborimu` (page 43).

Both readings, neither changes the verdict: counting inconsistent placements as misses (plan) gives 6 of 9; dropping them and scoring the 8
consistent places gives 6 of 8. Both are below the bar of 7.

## What the plan got wrong or left loose

- The task named `dl/ivtff` as the transcription source. That folder is absent; the T423/T538 loader reads `ZL3b-n.txt`, as the coordinator confirmed.
- The task text says "No decoding of the manuscript: measure only" and also that decoding is lifted. The coordinator confirmed the lift. Only 60-unit windows at test places are stored, and no manuscript window exists because the manuscript was not solved.
- The plan's solve count reads "78 control and 523 manuscript specs, of which about 590 need a solve"; the specs sum to 601 and about 590 is that sum without the inconsistent test places.
- The byte-identity rerun (8 control solves under another `PYTHONHASHSEED`) was started, then dropped by the coordinator since a control-failed verdict scores nothing on the manuscript. Hash-order independence is therefore shown only for `prepare` (all five seeds gave the same `specs.json`), not for the solves.
- The control uses one blind segmentation and one key for all 9 plants, so the 9 places are not independent.

## Commands

| Command | Exit |
|---|---|
| `t475_cribs.py ... prepare` under `PYTHONHASHSEED` 0 to 4 (`specs.json` md5 `25f200fa2c30b9dddfe0b1122644a101` for all) | 0 each |
| `t475_run.sh <worktree> <dl> results/t475 4 control` (78 solves, 4 workers, `nice -n 10`, about 4.5 h) | 0 |
| `t475_cribs.py ... voynich` | not run (control failed) |
| `t475_run.sh ... rerun 1` | stopped by the coordinator, output discarded |
| `t475_graph.py results/t475` | 0 |

Files: `specs.json`, `control.jsonl`, `control.log`, `values.md`, `done.txt`, `t475_control_z.svg`.

## Recommended next

- Find why the solver stalls at pages 39 and 48 even with 18 pins held (a restart or move budget problem, or a bad blind split of those pages), then rerun the control.
- If the control still fails at 7 of 9, test whether a crib of 18 letters is too short for this solver and segmenter, using a planted Latin passage of 60 units.
