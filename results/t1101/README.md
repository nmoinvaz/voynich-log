# T1101: replay of T721

**supported.** Every decisive number in T721 and F811 reproduces. All eight gate, score, log and report files are byte-identical to results/t721. Full replay, both readings, no subset.

## Byte comparison (results/t721 against results/t1101/replay)

| File | Match |
|---|---|
| gate_ZL3b.json | identical |
| gate_IT2a.json | identical |
| score_ZL3b.json | identical |
| score_IT2a.json | identical |
| gate.log | identical |
| score.log | identical |
| report.log | identical (second report run, see below) |
| t721.md | identical (second report run) |

## Numbers in F811 and notes.md

Replayed values are read from score_*.json and gate_*.json.

| Number | Logged | Replayed | Match |
|---|---|---|---|
| ZL3b verdict | run-start habit | run-start habit | yes |
| ZL3b post-stem pairs / pages | 452 / 87 | 452 / 87 | yes |
| Pairs match T343 (results/t343.md) | 452 | 452 | yes |
| ZL3b post-stem total / expected | 49 / 31.4 | 49 / 31.36 | yes |
| ZL3b post-stem O/E, interval | 1.56, 1.30-1.88 | 1.562, 1.297-1.881 | yes |
| ZL3b post-stem p | .0001 | .0001 | yes |
| IT2a verdict | run-start habit | run-start habit | yes |
| IT2a post-stem pairs / pages | 465 / 90 | 465 / 90 | yes |
| IT2a post-stem total / expected | 50 / 33.9 | 50 / 33.91 | yes |
| IT2a post-stem O/E, interval, p | 1.47, 1.23-1.75, .0002 | 1.475, 1.231-1.751, .0002 | yes |
| ZL3b openers total / expected | 225 / 125.8 | 225 / 125.75 | yes |
| ZL3b openers O/E, interval | 1.79, 1.63-1.95 | 1.789, 1.633-1.949 | yes |
| Opener interval contains post-stem comparison (1.30-1.88 holds 1.79) | yes | yes | yes |
| ZL3b last-before total / expected | 51 / 51.3 | 51 / 51.33 | yes |
| ZL3b last-before O/E, interval, p | .99, .81-1.16, .567 | .994, .807-1.165, .5673 | yes |
| IT2a last-before total / expected / O/E | 52 / 50.4 / 1.03 | 52 / 50.36 / 1.033 | yes |
| ZL3b post-stem O/E per pair, range | 1.13-2.55, all seven above 1 | 1.135-2.549 | yes |
| ZL3b post-stem count per pair, range | 2-21 | 2-21 | yes |
| ZL3b post-stem same-glyph O / E / O/E | 73 / 121.5 / .60 | 73 / 121.51 / .601 | yes |
| IT2a post-stem same-glyph O / E / O/E | 77 / 126.7 / .61 | 77 / 126.72 / .608 | yes |
| ZL3b opener same-glyph O / E / O/E | 59 / 202.2 / .29 | 59 / 202.20 / .292 | yes |
| IT2a opener same-glyph O/E | .29 | .290 | yes |
| ZL3b post-stem q same-glyph O / E | 0 / 3.7 | 0 / 3.73 | yes |
| Gate planted total, ZL3b / IT2a | 43 / 46 | 43 / 46 | yes |
| Gate detected of 20, ZL3b / IT2a | 20 / 20 | 20 / 20 | yes |
| Gate false of 20, ZL3b / IT2a | 1 / 0 | 1 / 0 | yes |

## Commands

The wrapper is run from any directory; it changes into ~/Source/voynich-research itself. The whole chain ran under `gtimeout 3600` (exit 0).

| Command | Exit |
|---|---|
| scripts/t1101_t721_run.sh fixture | 0 |
| scripts/t1101_t721_run.sh gate | 0 |
| scripts/t1101_t721_run.sh score | 0 |
| scripts/t1101_t721_run.sh report (with notes.md copied in) | 0 |
| scripts/t1101_t721_run.sh report (without notes.md) | 0 |
| t721_post.py ... fixture --mutate=lastgap | 1 (fails as intended) |
| t721_post.py ... fixture --mutate=strict | 1 (fails as intended) |
| t721_post.py ... fixture --mutate=cut | 1 (fails as intended) |

`scripts/t1101_t721_run.sh` is a sed copy of `scripts/t721_run.sh`. Only S (this worktree's scripts) and OUT (results/t1101/replay) differ. The T721 Python scripts are unchanged. No solver or pool. Wall time about 8 minutes under load average 100-225.

Home paths in mutate_*.log are rewritten as ~.

## Departure from plan.md

plan.md copied results/t721/notes.md into the replay folder before the report phase. T721's report.log and t721.md were written before notes.md existed, so the first report run differed from them by the appended notes only (lines 78-87). notes.md was moved out and the report phase rerun. done.report.txt records both runs.

## Not replayed

F811's notes cite T658's ratio 1.37 and T343's IT2a link test (z -2.74). They come from other tasks' scripts and were not rerun. The gate was committed (ee963fc3) before the results commit (51e1058f), as F811 says.

No disagreement with the text of F811 or notes.md was found.
