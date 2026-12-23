# T1100 · Does T719 reproduce on a replay of its own scripts?

**Verdict: supported.** Every number F831 decides on reproduces exactly. All five ZL3b score files, which carry the ZL values, bars, gates and presence calls, are byte-identical. The IT2a gate counts, z and O/E match too. `verdicts.json`, both bootstraps, `expect.md` and `repro.json` are byte-identical. `t719.md` differs on one line, given below.

**One F831 check does not reproduce on this Mac.** F831 says unplanted bases and real per-hand values equal T690's files in all 10 cells. The scripts test that with exact float equality. Here it holds for 1 of 10 cells (unplanted) and 9 of 10 (real values). `t719.md:109` prints "2 NO" where T719 has "2 yes". T719's `plan.md` says any mismatch stops the task; the script records it and carries on. I count this as a check on the machine, not one of F831's deciding numbers. A reader who counts it as deciding would read this replay as refuted.

**Cause: the math library's `log2`.** T719 ran on a Linux sprite; its glibc `log2` and Apple's differ by 1 ulp on 0.14% of inputs. MI is a sum of `log2` terms (`scripts/t325_oddity_screen.py:66`). With glibc 2.39's `log2` built here and swapped in, 3,654 of 3,658 JSON values match exactly. The last 3 values and 1 flag remain unexplained.

## Differences in the unchanged replay

77 of 3,658 JSON values differ: 67 floats and 10 flags.

| Differs | Count | Largest difference |
|---|---:|---|
| `mi_z` and the calibration means, sd and MI bar built from it | 67 floats | 1.4e-14 absolute, 2.9e-14 relative |
| `unplanted_equals_t690` (line 479 of 9 gate files; all but `gate_ZL3b_A-1.json`) | 9 flags | true → false |
| `score_IT2a_2.json:23` `equals_t690` | 1 flag | true → false |

The float differences are in 3 MI calibrations, all 10 gate files and 2 IT2a score files. `score_IT2a_2.json:9` reads 57.21815797545371 in T719 and 57.2181579754537 here. `score_IT2a_3.json:14` reads 0.8840337919119061 and 0.8840337919119062. `t719.svg:89` differs in the host name in the footnote.

## Files

| File | Unchanged replay | With glibc `log2` |
|---|---|---|
| `boot_IT2a.json` | identical | identical |
| `boot_ZL3b.json` | identical | identical |
| `calib_IT2a_A_mi.json` | differs | identical |
| `calib_IT2a_A_same.json` | identical | identical |
| `calib_IT2a_B_mi.json` | differs | identical |
| `calib_IT2a_B_same.json` | identical | identical |
| `calib_ZL3b_A_mi.json` | differs | identical |
| `calib_ZL3b_A_same.json` | identical | identical |
| `calib_ZL3b_B_mi.json` | identical | identical |
| `calib_ZL3b_B_same.json` | identical | identical |
| `expect.md` | identical | identical |
| `gate_IT2a_1.json` | differs | differs |
| `gate_IT2a_2.json` | differs | differs |
| `gate_IT2a_3.json` | differs | differs |
| `gate_IT2a_5.json` | differs | identical |
| `gate_IT2a_A-1.json` | differs | identical |
| `gate_ZL3b_1.json` | differs | identical |
| `gate_ZL3b_2.json` | differs | identical |
| `gate_ZL3b_3.json` | differs | identical |
| `gate_ZL3b_5.json` | differs | identical |
| `gate_ZL3b_A-1.json` | differs | identical |
| `logs/boot-IT2a.log` | identical | identical |
| `logs/boot-ZL3b.log` | identical | identical |
| `logs/calib-IT2a-A-mi.log` | identical | identical |
| `logs/calib-IT2a-A-same.log` | identical | identical |
| `logs/calib-IT2a-B-mi.log` | differs | identical |
| `logs/calib-IT2a-B-same.log` | identical | identical |
| `logs/calib-ZL3b-A-mi.log` | identical | identical |
| `logs/calib-ZL3b-A-same.log` | identical | identical |
| `logs/calib-ZL3b-B-mi.log` | identical | identical |
| `logs/calib-ZL3b-B-same.log` | identical | identical |
| `logs/gate-IT2a-1.log` | differs | identical |
| `logs/gate-IT2a-2.log` | differs | differs |
| `logs/gate-IT2a-3.log` | differs | identical |
| `logs/gate-IT2a-5,A-1.log` | differs | identical |
| `logs/gate-ZL3b-1.log` | differs | identical |
| `logs/gate-ZL3b-2.log` | differs | identical |
| `logs/gate-ZL3b-3.log` | differs | identical |
| `logs/gate-ZL3b-5,A-1.log` | differs | identical |
| `logs/score-IT2a.log` | differs | identical |
| `logs/score-ZL3b.log` | identical | identical |
| `repro.json` | identical | identical |
| `score_IT2a_1.json` | identical | identical |
| `score_IT2a_2.json` | differs | identical |
| `score_IT2a_3.json` | differs | identical |
| `score_IT2a_5.json` | identical | identical |
| `score_IT2a_A-1.json` | identical | identical |
| `score_ZL3b_1.json` | identical | identical |
| `score_ZL3b_2.json` | identical | identical |
| `score_ZL3b_3.json` | identical | identical |
| `score_ZL3b_5.json` | identical | identical |
| `score_ZL3b_A-1.json` | identical | identical |
| `t719.md` | differs | identical |
| `t719.svg` | differs | differs |
| `verdicts.json` | identical | identical |

`order.txt` and `plan.md` are T719's hand-written records and `superseded/` holds output of an older script; none is replayed. `t719.svg` differs only in the host footnote in both runs.

## F831, unchanged replay

| Source | Number | T719 | Replay | Equal |
|---|---|---|---|---|
| F831 | ZL MI plant found /20, hands 1-3 | 20, 20, 20 | 20, 20, 20 | yes |
| F831 | ZL same-glyph plant found /20, hands 1-3 | 20, 17, 17 | 20, 17, 17 | yes |
| F831 | ZL MI z, hands 1-3 | 31.9, 65.7, 71.6 | 31.9, 65.7, 71.6 | yes |
| F831 | ZL same-glyph z, hands 1-3 | -7.1, -6.5, -4.3 | -7.1, -6.5, -4.3 | yes |
| F831 | ZL same-glyph O/E, hands 1-3 | .72, .74, .83 | .72, .74, .83 | yes |
| F831 | IT2a same-glyph z, hands 1-3 | -5.5, -4.9, -1.3 | -5.5, -4.9, -1.3 | yes |
| F831 | IT2a same-glyph O/E, hands 1-3 | .77, .81, .94 | .77, .81, .94 | yes |
| F831 | IT2a same-glyph plant found /20, hands 1-3 | 19, 9, 15 | 19, 9, 15 | yes |
| F831 | all three ZL hands testable and past both bars | yes, yes, yes | yes, yes, yes | yes |
| F831 | ZL MI half, same-glyph half, item 2 | shared, shared, shared | shared, shared, shared | yes |
| F831 | IT2a MI half, same-glyph half, item 2 | shared, untestable, untestable | shared, untestable, untestable | yes |
| F831 | IT2a hands testable on same-glyph half (of 1-3) | 1 | 1 | yes |
| F831 | hand 5 and A-1 untestable on same-glyph half, both readings | yes | yes | yes |
| F831 | pooled item 2 checks against T389 and T690 | all true | all true | yes |
| F831 | cells whose unplanted bases equal T690's | 10 | 1 | **no** |
| F831 | cells whose real values equal T690's | 10 | 9 | **no** |
| F831 | 8 calibrations within 4% of halfway | yes | yes | yes |

With glibc `log2` the two failing rows read: unplanted bases 9 of 10, real values 10 of 10.

## Per hand, T719 against the unchanged replay

One number per cell means T719 and the replay print the same at this precision. "Exact" says whether the whole score file is byte-identical.

| Reading | Hand | MI plant /20 | Same plant /20 | MI bar | MI z | Same bar | Same z | Same O/E | Present MI, same | Exact |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| ZL3b | 1 | 20 | 20 | 1.8455 | 31.8907 | -0.9162 | -7.1269 | 0.7236 | yes, yes | yes |
| ZL3b | 2 | 20 | 17 | 1.2928 | 65.6917 | -0.9424 | -6.4538 | 0.7381 | yes, yes | yes |
| ZL3b | 3 | 20 | 17 | 2.2075 | 71.5512 | -1.6720 | -4.3460 | 0.8254 | yes, yes | yes |
| ZL3b | 5 | 20 | 4 | 1.3837 | 7.9776 | -1.6450 | -0.4243 | 0.9615 | yes, no | yes |
| ZL3b | A-1 | 14 | 4 | 0.8366 | 8.7283 | -2.0602 | -1.1531 | 0.8092 | yes, no | yes |
| IT2a | 1 | 20 | 19 | 1.5361 | 27.1372 | -1.2470 | -5.4876 | 0.7702 | yes, yes | yes |
| IT2a | 2 | 20 | 9 | 1.0938 | 57.2182 | -1.3130 | -4.9370 | 0.8098 | yes, yes | no |
| IT2a | 3 | 20 | 15 | 0.8840 | 69.8130 | -1.0835 | -1.2556 | 0.9429 | yes, yes | no |
| IT2a | 5 | 20 | 6 | 1.4068 | 9.0685 | -1.2670 | -0.6795 | 0.9344 | yes, no | yes |
| IT2a | A-1 | 6 | 2 | 2.1747 | 8.3189 | -2.0459 | -1.1590 | 0.8100 | yes, no | yes |

## Calibration

| Reading | Lang | Half | Logged z | Base mean | Target | Strength | Planted mean | File exact |
|---|---|---|---:|---:|---:|---:|---:|---|
| ZL3b | A | mi | 33.30 | -0.37 | 16.47 | 0.5259 | 16.54 | no |
| ZL3b | A | same | -6.79 | 0.19 | -3.30 | 0.2655 | -3.24 | yes |
| ZL3b | B | mi | 102.24 | 0.18 | 51.21 | 0.5820 | 50.37 | yes |
| ZL3b | B | same | -6.76 | -0.37 | -3.56 | 0.1747 | -3.63 | yes |
| IT2a | A | mi | 29.78 | -0.13 | 14.82 | 0.5332 | 14.27 | no |
| IT2a | A | same | -5.31 | -0.27 | -2.79 | 0.2064 | -2.70 | yes |
| IT2a | B | mi | 102.05 | -0.23 | 50.91 | 0.6096 | 51.47 | no |
| IT2a | B | same | -4.38 | -0.10 | -2.24 | 0.1162 | -2.23 | yes |

These rows equal the calibration table in T719's `plan.md`, and the 10 rows of its expected-detection table equal the replayed `expect.md`.

## Commands

`sh scripts/t1100_run.sh WORKDIR`, then `python3.14 -I -B scripts/t1100_compare.py results/t719 results/t1100/replay/t719 results/t1100`. The exact T719 command lines are in `plan.md`. Python 3.14.10, `-I -B`, at most 2 processes at `nice -n 10`. No script was patched. The wrapper links `replay/t690` to `results/t690` for `t719_expect.py`.

| Step | Exit | Seconds |
|---|---:|---:|
| repro | 0 | 10 |
| calib-ZL3b-A-mi | 0 | 68 |
| calib-ZL3b-A-same | 0 | 79 |
| calib-ZL3b-B-same | 0 | 174 |
| calib-ZL3b-B-mi | 0 | 244 |
| calib-IT2a-A-mi | 0 | 65 |
| calib-IT2a-A-same | 0 | 77 |
| calib-IT2a-B-mi | 0 | 156 |
| calib-IT2a-B-same | 0 | 215 |
| expect | 0 | 0 |
| gate-ZL3b-1 | 0 | 64 |
| gate-ZL3b-2 | 0 | 64 |
| gate-ZL3b-5,A-1 | 0 | 18 |
| gate-ZL3b-3 | 0 | 69 |
| gate-IT2a-1 | 0 | 65 |
| gate-IT2a-2 | 0 | 65 |
| gate-IT2a-3 | 0 | 67 |
| gate-IT2a-5,A-1 | 0 | 18 |
| score-IT2a | 0 | 4 |
| score-ZL3b | 0 | 4 |
| boot-IT2a | 0 | 75 |
| boot-ZL3b | 0 | 75 |
| report | 0 | 0 |
| graph | 0 | 0 |

24 steps, 1,676 s of process time. The compare script exited 0.

The first attempt failed in my wrapper: `xargs -n 1` split each command into words, so no calibration ran and the script carried on. I fixed the wrapper (commit 6045382b), moved the partial outputs to the Trash and reran everything.

## Diagnostic runs

Neither run counts toward the verdict. Both repeat the whole replay with `math.log2` replaced.

| Run | `log2` used | Result |
|---|---|---|
| `scripts/t1100_crlog2.py` | correctly rounded (gmpy2 2.3.2) | same files differ (`glog2/crlog2_files.csv`) |
| `scripts/t1100_glog2.py` | glibc 2.39, built by `scripts/t1100_glog2_build.sh` | 4 JSON values differ (`glog2/files.csv`, `glog2/claims.csv`) |

The 4 left with glibc `log2`:

| File:line | T719 | Replay |
|---|---|---|
| `gate_IT2a_1.json:120` | 1.1584251085020674 | 1.1584251085020671 |
| `gate_IT2a_2.json:428` | -0.09797504993445168 | -0.09797504993445166 |
| `gate_IT2a_3.json:189` | 0.6448470896615781 | 0.644847089661578 |
| `gate_IT2a_2.json:479` | true | false |

Two other builds of the same source (no fused contraction, and no fused multiply-add) did not remove them on the 3 cells. The sprite's exact libm build and Python version are not recorded.

## Files here

- `compare.csv`: all 3,658 JSON values, T719 beside the replay.
- `claims.csv`: F831, `order.txt` hashes and the two `plan.md` tables. The 13 `order.txt` hashes that differ are the 3 calibrations and 10 gate files above.
- `files.csv`: byte comparison per file.
- `replay/`: the replayed outputs and `texts.sha256`. No file exceeds 100 kB.
