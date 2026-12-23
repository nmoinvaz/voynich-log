# T1118: does T718 reproduce on a replay of its own scripts?

**Verdict: supported.** Every number F873 states reproduces exactly: the four calls, the gates, the half-plant counts, the
calibration outcomes, hand 2's gains and the quire M ranks. `t718.md`, which holds T718's result tables, is byte-identical.

The raw files are not all byte-identical. 44 of 3,779 JSON values differ, all floats, by at most 1.2e-13 relative. All 544 counts,
calls, flags and names are equal. No number changes at the precision T718 or F873 prints it. The verdict reads "decisive number"
as F873's numbers at their printed precision, not every bit of every stored float.

Cause of the last-digit differences: most likely the machine. T718 ran on x86 Linux and this replay on arm64 macOS. T718's own
rerun of one gate cell across two x86 machines was byte-identical; here that cell differs in one value at 6e-16. The replayed
pooled z 6.0441855742728405 equals the T389 constant in `t718_common.py`, where T689 and T718 on x86 both got 6.04418557427284.
I did not rerun on x86 to test this.

## Scope

Full replay, no subset. 49 minutes of process time, 28 minutes on the clock with at most 2 processes at `nice -n 10`.
No old script was changed, patched or copied. No solver call. Versions are in `plan.md`.

Not compared:

- `t718_xgate.py` was not run: T718 committed none of its output.
- `ORDER.md` and `REPORT.md` are written by hand. REPORT.md's numbers are in the first table below.
- `logs/report.err` is empty in T718; the replay wrote stdout and stderr together to `logs/report.log`.
- plan.md's "sd about .5" comes from a single-draw check with no saved output.

## Numbers quoted in F873, REPORT.md and plan.md

A first pass marked one row unequal: it took plan.md's "median .9 and sd 1.7" over all 300 check bases. The text means the last
check's 100, which give 0.9 and 1.7 in both T718's file and the replay.

| Source | Number | Logged | Replay | Equal |
|---|---|---|---|---|
| F873 | ZL3b item 1 call | untestable | untestable | yes |
| F873 | ZL3b item 3 call | shared | shared | yes |
| F873 | IT2a item 1 call | untestable | untestable | yes |
| F873 | IT2a item 3 call | untestable | untestable | yes |
| F873 | ZL3b hands passing the item 3 gate and above the bar | 1 2 3 | 1 2 3 | yes |
| F873 | IT2a hands passing the item 3 gate | 2 | 2 | yes |
| F873 | IT2a hand 1 item 3 half plants found of 20 | 15 | 15 | yes |
| F873 | IT2a hand 2 item 3 half plants found of 20 | 19 | 19 | yes |
| F873 | IT2a hand 3 item 3 half plants found of 20 | 14 | 14 | yes |
| REPORT | IT2a hand 2 item 1 half plants found of 20 | 3 | 3 | yes |
| REPORT | IT2a hand 3 item 1 half plants found of 20 | 1 | 1 | yes |
| F873 | ZL3b hand 2 item 1 gain | +0.18 | +0.18 | yes |
| REPORT | ZL3b hand 2 passes the item 1 gate | False | False | yes |
| F873 | IT2a hand 2 item 1 gain | +0.22 | +0.22 | yes |
| REPORT | IT2a hand 2 passes the item 1 gate | False | False | yes |
| F873 | ZL3b item 1_A half plant calibrates within 10% | False | False | yes |
| F873 | ZL3b item 1_B half plant calibrates within 10% | False | False | yes |
| F873 | IT2a item 1_A half plant calibrates within 10% | False | False | yes |
| REPORT | IT2a item 1 B calibrates | True | True | yes |
| plan addendum 1 | ZL3b 3_A q / checks / planted / halfway / ratio | 0.516 / 2 / 3.106 / 3.075 / 1.01 | 0.516 / 2 / 3.106 / 3.075 / 1.01 | yes |
| plan addendum 1 | ZL3b 3_B q / checks / planted / halfway / ratio | 0.261 / 1 / 5.811 / 5.925 / 0.98 | 0.261 / 1 / 5.811 / 5.925 / 0.98 | yes |
| plan addendum 1 | ZL3b 1_A q / checks / planted / halfway / ratio | 0.005 / 3 / 1.190 / 1.007 / 1.18 | 0.005 / 3 / 1.190 / 1.007 / 1.18 | yes |
| plan addendum 1 | ZL3b 1_B q / checks / planted / halfway / ratio | 0.040 / 3 / 0.350 / 0.243 / 1.44 | 0.040 / 3 / 0.350 / 0.243 / 1.44 | yes |
| plan addendum 2 | IT2a 3_A q / checks | 0.518 / 1 | 0.518 / 1 | yes |
| plan addendum 2 | IT2a 3_B q / checks | 0.257 / 1 | 0.257 / 1 | yes |
| plan addendum 2 | IT2a 1_A q / checks | 0.198 / 3 | 0.198 / 3 | yes |
| plan addendum 2 | IT2a 1_B q / checks | 0.042 / 1 | 0.042 / 1 | yes |
| REPORT | IT2a 1 A planted / halfway | 4.19 | 4.19 | yes |
| plan addendum 2 | IT2a 1 B planted / target | 0.161 / 0.165 | 0.161 / 0.165 | yes |
| plan addendum 1 | pooled A item 1 base means, range | 1.1 to 1.4 | 1.1 to 1.4 | yes |
| plan addendum 1 | pooled A item 1 base median / sd (last check's 100 bases) | 0.9 / 1.7 | 0.9 / 1.7 | yes |
| plan addendum 1 | pooled B item 1 base sd (last check's 100 bases) | 0.6 | 0.6 | yes |
| plan addendum 1 | pooled B item 1 mean at q .125 / .25 | 1.2 / 4.4 | 1.2 / 4.4 | yes |
| plan addenda | expected ZL3b_3_1: pooled share / cell share / chance | 0.96 / 0.93 / 0.99 | 0.96 / 0.93 / 0.99 | yes |
| plan addenda | expected ZL3b_3_2: pooled share / cell share / chance | 1.00 / 0.99 / 1.00 | 1.00 / 0.99 / 1.00 | yes |
| plan addenda | expected ZL3b_3_3: pooled share / cell share / chance | 1.00 / 0.99 / 1.00 | 1.00 / 0.99 / 1.00 | yes |
| plan addenda | expected IT2a_3_1: pooled share / cell share / chance | 0.88 / 0.84 / 0.78 | 0.88 / 0.84 / 0.78 | yes |
| plan addenda | expected IT2a_3_2: pooled share / cell share / chance | 1.00 / 0.98 / 1.00 | 1.00 / 0.98 / 1.00 | yes |
| plan addenda | expected IT2a_3_3: pooled share / cell share / chance | 1.00 / 0.98 / 1.00 | 1.00 / 0.98 / 1.00 | yes |
| plan addenda | expected IT2a_1_2: pooled share / cell share / chance | 0.22 / 0.22 / 0.00 | 0.22 / 0.22 / 0.00 | yes |
| plan addenda | expected IT2a_1_3: pooled share / cell share / chance | 0.22 / 0.22 / 0.00 | 0.22 / 0.22 / 0.00 | yes |
| REPORT | ZL3b without quire M: item 3 z / own bar | 5.35 / 0.83 | 5.35 / 0.83 | yes |
| REPORT | ZL3b without quire M: item 1 gain / hand 2's bar | +0.61 / +0.75 | +0.61 / +0.75 | yes |
| REPORT | ZL3b quire M item 1 gain / median of draws | +0.08 / +0.76 | +0.08 / +0.76 | yes |
| REPORT | ZL3b quire M item 3 z / median of draws | 4.44 / 5.83 | 4.44 / 5.83 | yes |
| F873 | ZL3b draws at or above quire M, item 3 / item 1 | 16 / 20 | 16 / 20 | yes |
| REPORT | IT2a without quire M: item 3 z / own bar | 5.16 / 1.27 | 5.16 / 1.27 | yes |
| REPORT | IT2a without quire M: item 1 gain / hand 2's bar | +0.90 / +0.24 | +0.90 / +0.24 | yes |
| REPORT | IT2a quire M item 1 gain / median of draws | +0.07 / +0.83 | +0.07 / +0.83 | yes |
| REPORT | IT2a quire M item 3 z / median of draws | 4.82 / 5.53 | 4.82 / 5.53 | yes |
| F873 | IT2a draws at or above quire M, item 3 / item 1 | 16 / 20 | 16 / 20 | yes |
| F873 | ZL3b per-hand values match T689 | True | True | yes |
| plan | ZL3b pooled repro | True | True | yes |
| F873 | IT2a per-hand values match T689 | True | True | yes |
| plan | IT2a pooled repro | True | True | yes |
| REPORT | table lines of the calibration, cell and quire M sections found in the replayed t718.md | 54 | 54 | yes |

## Every file under results/t718

`compare.csv` lists all 3,779 JSON values with both copies. `replay/` holds the replayed files; none is over 100 kB.

| File under results/t718 | Bytes | JSON values | Bit equal | Largest relative difference |
|---|---|---:|---:|---:|
| calib_IT2a_1_A.json | identical | 642 | 642 |  |
| calib_IT2a_1_B.json | identical | 225 | 225 |  |
| calib_IT2a_3_A.json | differs | 73 | 72 | 2e-16 |
| calib_IT2a_3_B.json | differs | 73 | 69 | 1e-15 |
| calib_ZL3b_1_A.json | differs | 642 | 641 | 6e-14 |
| calib_ZL3b_1_B.json | identical | 642 | 642 |  |
| calib_ZL3b_3_A.json | differs | 129 | 124 | 1e-15 |
| calib_ZL3b_3_B.json | differs | 73 | 65 | 5e-16 |
| expected.json | identical | 52 | 52 |  |
| expected.md | identical |  |  |  |
| explore_IT2a.json | differs | 78 | 75 | 4e-16 |
| explore_ZL3b.json | differs | 78 | 76 | 1e-16 |
| gate_IT2a_1_1.json | identical | 32 | 32 |  |
| gate_IT2a_1_3.json | differs | 52 | 47 | 1e-13 |
| gate_IT2a_2_1.json | identical | 52 | 52 |  |
| gate_IT2a_2_3.json | differs | 52 | 49 | 4e-16 |
| gate_IT2a_3A_1.json | identical | 32 | 32 |  |
| gate_IT2a_3A_3.json | identical | 32 | 32 |  |
| gate_IT2a_3_1.json | identical | 52 | 52 |  |
| gate_IT2a_3_3.json | differs | 52 | 48 | 8e-16 |
| gate_IT2a_5_1.json | identical | 32 | 32 |  |
| gate_IT2a_5_3.json | identical | 32 | 32 |  |
| gate_ZL3b_1_1.json | identical | 32 | 32 |  |
| gate_ZL3b_1_3.json | differs | 52 | 51 | 2e-16 |
| gate_ZL3b_2_1.json | identical | 32 | 32 |  |
| gate_ZL3b_2_3.json | differs | 52 | 49 | 3e-16 |
| gate_ZL3b_3A_1.json | identical | 32 | 32 |  |
| gate_ZL3b_3A_3.json | identical | 32 | 32 |  |
| gate_ZL3b_3_1.json | identical | 32 | 32 |  |
| gate_ZL3b_3_3.json | differs | 52 | 51 | 6e-16 |
| gate_ZL3b_5_1.json | identical | 32 | 32 |  |
| gate_ZL3b_5_3.json | identical | 32 | 32 |  |
| logs/calib_IT2a_1_A.log | identical but for run times |  |  |  |
| logs/calib_IT2a_1_B.log | identical but for run times |  |  |  |
| logs/calib_IT2a_3_A.log | identical but for run times |  |  |  |
| logs/calib_IT2a_3_B.log | identical but for run times |  |  |  |
| logs/calib_ZL3b_1_A.log | identical but for run times |  |  |  |
| logs/calib_ZL3b_1_B.log | identical but for run times |  |  |  |
| logs/calib_ZL3b_3_A.log | identical but for run times |  |  |  |
| logs/calib_ZL3b_3_B.log | identical but for run times |  |  |  |
| logs/gate_IT2a_1_1.log | identical but for run times |  |  |  |
| logs/gate_IT2a_1_3.log | identical but for run times |  |  |  |
| logs/gate_IT2a_2_1.log | identical but for run times |  |  |  |
| logs/gate_IT2a_2_3.log | identical but for run times |  |  |  |
| logs/gate_IT2a_3A_1.log | identical but for run times |  |  |  |
| logs/gate_IT2a_3A_3.log | identical but for run times |  |  |  |
| logs/gate_IT2a_3_1.log | identical but for run times |  |  |  |
| logs/gate_IT2a_3_3.log | identical but for run times |  |  |  |
| logs/gate_IT2a_5_1.log | identical but for run times |  |  |  |
| logs/gate_IT2a_5_3.log | identical but for run times |  |  |  |
| logs/gate_ZL3b_1_1.log | identical but for run times |  |  |  |
| logs/gate_ZL3b_1_3.log | identical but for run times |  |  |  |
| logs/gate_ZL3b_2_1.log | identical but for run times |  |  |  |
| logs/gate_ZL3b_2_3.log | identical but for run times |  |  |  |
| logs/gate_ZL3b_3A_1.log | identical but for run times |  |  |  |
| logs/gate_ZL3b_3A_3.log | identical but for run times |  |  |  |
| logs/gate_ZL3b_3_1.log | identical but for run times |  |  |  |
| logs/gate_ZL3b_3_3.log | identical but for run times |  |  |  |
| logs/gate_ZL3b_5_1.log | identical but for run times |  |  |  |
| logs/gate_ZL3b_5_3.log | identical but for run times |  |  |  |
| logs/repro_IT2a.log | identical but for run times |  |  |  |
| logs/repro_ZL3b.log | identical but for run times |  |  |  |
| logs/score_explore_IT2a.log | equal to 10 significant digits |  |  |  |
| logs/score_explore_ZL3b.log | equal to 10 significant digits |  |  |  |
| logs/score_observed_IT2a.log | equal to 10 significant digits |  |  |  |
| logs/score_observed_ZL3b.log | identical |  |  |  |
| plan.md | input copy |  |  |  |
| plan.sha256 | input copy |  |  |  |
| repro_IT2a.json | differs | 31 | 30 | 5e-16 |
| repro_ZL3b.json | differs | 31 | 30 | 1e-16 |
| repro_hands_IT2a.json | identical | 1 | 1 |  |
| repro_hands_ZL3b.json | identical | 1 | 1 |  |
| score_IT2a.json | differs | 104 | 103 | 4e-16 |
| score_ZL3b.json | identical | 104 | 104 |  |
| t718.md | identical |  |  |  |
| t718.svg | identical but for the host line |  |  |  |

## Commands and exit codes

`sh scripts/t1118_run.sh` (exit 0), then `uv run -q --no-project python -I -B scripts/t1118_compare.py .` (exit 0).
The commands behind each step are in `plan.md`. Steps as logged in `run.log`:

| Step | Exit | Seconds |
|---|---:|---:|
| repro_ZL3b | 0 | 6 |
| repro_IT2a | 0 | 7 |
| pooled_check | 0 | 44 |
| calib_ZL3b_1_A | 0 | 422 |
| calib_ZL3b_1_B | 0 | 493 |
| calib_ZL3b_3_B | 0 | 291 |
| calib_IT2a_3_B | 0 | 291 |
| calib_ZL3b_3_A | 0 | 205 |
| calib_IT2a_1_A | 0 | 469 |
| calib_IT2a_1_B | 0 | 249 |
| calib_IT2a_3_A | 0 | 130 |
| expected | 0 | 0 |
| gates | 0 | 232 |
| score_observed_ZL3b | 0 | 7 |
| score_observed_IT2a | 0 | 7 |
| score_explore_ZL3b | 0 | 54 |
| score_explore_IT2a | 0 | 54 |
| report | 0 | 0 |

The gate cells inside the `gates` step, from `replay/done_gate.txt`:

20 of 20 cells, exit 0.
