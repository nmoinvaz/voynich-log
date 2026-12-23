# T1214: replay of T739

**Verdict: supported.** All 17 replayed files are byte-identical to results/t739, and every decisive number in F829 reproduces. No old script was changed. No decoding.

## Commands and exit codes

`O` is the absolute path of results/t1214/replay.

| Command | Exit | Seconds |
|---|---|---|
| `scripts/t1214_run.sh $O fixture` | 0 | 0 |
| `scripts/t1214_run.sh $O sweep 0` | 0 | 5 |
| `scripts/t1214_run.sh $O sweep 1` | 0 | 5 |
| `scripts/t1214_run.sh $O sweep 2` | 0 | 7 |
| `scripts/t1214_run.sh $O sweep 3` | 0 | 9 |
| `scripts/t1214_run.sh $O real` | 0 | 2 |
| `scripts/t1214_run.sh $O regate` | 0 | 16 |
| `cp results/t739/notes.md $O/` | 0 | - |
| `scripts/t1214_run.sh $O report` | 0 | 0 |
| `uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -I -B scripts/t739_graph.py $O` | 0 | - |
| `python3.14 -I -B scripts/t1214_compare.py` | 0 | - |

Sweeps ran two at a time at nice 10.

## Changes from T739's run

- `scripts/t1214_run.sh`: `t739_run.sh` with the output folder as an argument, scripts from this worktree, and `-I -B` in place of `PYTHONHASHSEED=0 -P -s -B`. The files are identical under a random hash seed, so no rerun with seed 0 was needed.
- `scripts/t1214_compare.py`: writes `replay/texts.sha256` and `compare.md`.
- No replayed file is over 100 kB, so all are committed. No drift rho or p enters these outputs.
- `replay/t739.svg` is the replayed graph. It equals T739's, so no new graph was drawn.

## Wording slips in T739 (not replay differences)

These are the same in the old and new numbers, and none changes the recommendation.

1. F829 and notes.md say binomial detection is "about 40% from E 5 to 15". The subset at E 4.93 detects 28.5%. The range is 40% to 42% only from E 7.9 to 14.9.
2. notes.md says the fixed plant detects 3% to 8% below its flip. That is mid-p's range; fixed detects 1% to 3.5%.
3. notes.md says false positives run 2 to 15 of 200. That holds for fixed and binomial; mid-p reaches 18.
4. F829's "at most .050" is .0502 at E 123.6. That is over the .05 in T739's tasks.csv question and under the .055 bar its plan fixed at 2f3ac6bb, before any detection count.

## Files (cmp against results/t739)

| File | Role | T739 bytes | Replay bytes | Numbers | Identical |
|---|---|---|---|---|---|
| fixture.log | replayed | 11 | 11 | - | yes |
| notes.md | copied input | 1380 | 1380 | - | yes |
| real.log | replayed | 92 | 92 | - | yes |
| real_base.json | replayed | 535 | 535 | 21 | yes |
| recommendation.json | replayed | 424 | 424 | 12 | yes |
| regate.json | replayed | 10239 | 10239 | 378 | yes |
| regate.log | replayed | 1424 | 1424 | - | yes |
| report.log | replayed | 7060 | 7060 | - | yes |
| sweep_0.json | replayed | 2120 | 2120 | 88 | yes |
| sweep_0.log | replayed | 512 | 512 | - | yes |
| sweep_1.json | replayed | 2116 | 2116 | 88 | yes |
| sweep_1.log | replayed | 493 | 493 | - | yes |
| sweep_2.json | replayed | 2133 | 2133 | 88 | yes |
| sweep_2.log | replayed | 514 | 514 | - | yes |
| sweep_3.json | replayed | 2144 | 2144 | 88 | yes |
| sweep_3.log | replayed | 518 | 518 | - | yes |
| t739.md | replayed | 7060 | 7060 | - | yes |
| t739.svg | replayed | 19297 | 19297 | - | yes |

763 numbers in the replayed JSON files.

## F829 numbers recomputed from the replay

| Quantity | F829 says | Replay |
|---|---|---|
| Opener subsets | 16 | 16 |
| E range | 3.9 to 124 | 3.91 to 123.64 |
| Recommended design | binomial | binomial |
| Binomial largest step (points) | 26 | 26.0 |
| Binomial 80% from E | 45.9 | 45.88 |
| Binomial max false-positive rate | at most .050 | 0.0502 |
| Fixed jump between E 15 and 20 | 1% to 100% | 1% to 100% |
| Mid-p max false-positive rate | .070 | 0.0695 |
| Binomial detection at E 3.9 | 14% | 14.0% |
| Binomial detection, E 5 to 15 | about 40% | 28.5% to 41.5% |
| Binomial detection at E 20 | 67% | 67.0% |
| Binomial detection at E 46 | 86% | 86.5% |
| Binomial detection at E 64 | 98% | 98.0% |
| T732 and T736 units | 18 | 18 |
| Of those, untestable under binomial | 18 | 18 |
| Of those, passed by the fixed gate | 8 | 8 |
| Subsets below E 10 with binomial mean above 1.37 E | all | 4 of 4 |
| T721 E (p .0001 is T721's stored score, not rerun) | 31 | 31.36 (stored p 0.0001) |

## 16 opener subsets (T739 and replay)

Detected and FP are out of 200. Rate is over 10,000 unplanted draws.

| E | Pairs | Cut | Plant | fixed det | binomial det | midp det | fixed FP | binomial FP | midp FP | fixed rate | binomial rate | midp rate | Same |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3.91 | 23 | 8 | 5 | 2 | 28 | 13 | 2 | 2 | 14 | 0.0121 | 0.0121 | 0.0508 | yes |
| 4.57 | 53 | 8 | 6 | 6 | 62 | 6 | 15 | 15 | 15 | 0.0358 | 0.0358 | 0.0358 | yes |
| 4.93 | 56 | 9 | 7 | 6 | 57 | 16 | 3 | 3 | 9 | 0.0215 | 0.0215 | 0.0695 | yes |
| 7.89 | 75 | 12 | 11 | 6 | 83 | 6 | 7 | 7 | 7 | 0.0401 | 0.0401 | 0.0401 | yes |
| 10.18 | 85 | 15 | 14 | 6 | 83 | 6 | 6 | 6 | 6 | 0.0332 | 0.0332 | 0.0332 | yes |
| 11.70 | 66 | 17 | 16 | 7 | 80 | 7 | 7 | 7 | 7 | 0.0330 | 0.0330 | 0.0330 | yes |
| 14.87 | 183 | 21 | 20 | 2 | 82 | 200 | 3 | 3 | 11 | 0.0256 | 0.0256 | 0.0527 | yes |
| 19.57 | 159 | 26 | 27 | 200 | 134 | 200 | 8 | 8 | 8 | 0.0449 | 0.0449 | 0.0449 | yes |
| 24.57 | 206 | 32 | 34 | 200 | 129 | 200 | 4 | 4 | 9 | 0.0325 | 0.0325 | 0.0544 | yes |
| 30.02 | 265 | 38 | 41 | 200 | 152 | 200 | 10 | 10 | 18 | 0.0338 | 0.0338 | 0.0570 | yes |
| 36.27 | 312 | 45 | 50 | 200 | 153 | 200 | 8 | 8 | 11 | 0.0347 | 0.0347 | 0.0558 | yes |
| 45.88 | 416 | 55 | 63 | 200 | 173 | 200 | 13 | 13 | 13 | 0.0465 | 0.0465 | 0.0465 | yes |
| 64.05 | 563 | 75 | 88 | 200 | 196 | 200 | 8 | 8 | 8 | 0.0427 | 0.0427 | 0.0427 | yes |
| 77.11 | 631 | 89 | 106 | 200 | 193 | 200 | 13 | 13 | 16 | 0.0453 | 0.0453 | 0.0621 | yes |
| 100.05 | 901 | 114 | 137 | 200 | 197 | 200 | 8 | 8 | 9 | 0.0361 | 0.0361 | 0.0460 | yes |
| 123.64 | 1155 | 138 | 169 | 200 | 200 | 200 | 12 | 12 | 12 | 0.0502 | 0.0502 | 0.0502 | yes |

## Real units (T739 and replay)

| Unit | Pairs | E | Cut | Plant | fixed det | binomial det | midp det | binomial rate | Same |
|---|---|---|---|---|---|---|---|---|---|
| ZL3b all 452 post-stem pairs | 452 | 31.36 | 39 | 43 | 200 | 166 | 200 | 0.0438 | yes |
| T732 ZL3b on M | 172 | 12.03 | 17 | 16 | 1 | 102 | 200 | 0.0192 | yes |
| T732 GC2a on M | 172 | 12.78 | 17 | 18 | 200 | 107 | 200 | 0.0418 | yes |
| T732 IT2a on M3 | 120 | 11.35 | 15 | 16 | 200 | 90 | 200 | 0.0508 | yes |
| T736 ZL3b hand 1 | 314 | 12.33 | 18 | 17 | 6 | 95 | 200 | 0.0250 | yes |
| T736 ZL3b hand 2 | 103 | 14.33 | 20 | 20 | 200 | 111 | 200 | 0.0300 | yes |
| T736 ZL3b hand 5 | 24 | 3.85 | 7 | 5 | 5 | 49 | 5 | 0.0211 | yes |
| T736 ZL3b section B | 45 | 5.50 | 9 | 8 | 11 | 72 | 11 | 0.0348 | yes |
| T736 ZL3b section H | 394 | 24.24 | 31 | 33 | 200 | 133 | 200 | 0.0444 | yes |
| T736 ZL3b currier A | 314 | 12.33 | 18 | 17 | 3 | 92 | 200 | 0.0292 | yes |
| T736 ZL3b currier B | 138 | 19.03 | 25 | 26 | 200 | 132 | 200 | 0.0411 | yes |
| T736 IT2a hand 1 | 333 | 13.98 | 20 | 19 | 7 | 78 | 200 | 0.0296 | yes |
| T736 IT2a hand 2 | 97 | 15.34 | 21 | 21 | 200 | 104 | 200 | 0.0294 | yes |
| T736 IT2a hand 5 | 24 | 3.72 | 7 | 5 | 4 | 45 | 4 | 0.0183 | yes |
| T736 IT2a section B | 39 | 5.39 | 9 | 7 | 6 | 86 | 6 | 0.0329 | yes |
| T736 IT2a section H | 392 | 24.60 | 32 | 34 | 200 | 141 | 200 | 0.0283 | yes |
| T736 IT2a section P | 33 | 3.92 | 7 | 5 | 3 | 44 | 3 | 0.0292 | yes |
| T736 IT2a currier A | 333 | 13.98 | 20 | 19 | 6 | 89 | 200 | 0.0274 | yes |
| T736 IT2a currier B | 132 | 19.92 | 26 | 27 | 200 | 118 | 200 | 0.0380 | yes |
