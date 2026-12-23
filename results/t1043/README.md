# T1043: replay of T380

**Verdict: supported.** T380 reproduces exactly on its own committed script. F389's numbers all match.

The replay is full, with no subset. Its reports and logs are byte-identical to results/t380/.
This covers ZL's "refuted" verdict and IT2a's "control-failed".
IT2a's control misses at z 2.9821 against a bar of 3, as F389 says (2.98). The report prints it as 3.0.

No old script was changed or patched. No decoding of the manuscript was run.

## Commands

The plan was committed before the runs (8a53f767). Started from ~/Source/voynich-log:

    nohup caffeinate -is sh $W/scripts/t1043_run.sh $W
    python3.14 -I -B $W/scripts/t1043_compare.py $W

The first runs T380's script, from ~/Source/voynich-research, with the commands in plan.md.

| Command | Exit code |
|---|---:|
| t1043_timing.py (first try, without the 4 arguments T380's imports read) | 1 |
| t1043_timing.py | 0 |
| t380_reset_without_forms.py, ZL3b-n | 0 |
| t380_reset_without_forms.py, IT2a-n | 0 |
| t1043_raw.py (IT2a-n again, z values logged) | 0 |
| t1043_compare.py | 0 |

At most 2 processes ran at once, at nice 10. The logged run alone took about 1.5 min.

## Files

| File | cmp |
|---|---|
| t380_ZL3b-n.md | identical |
| t380_IT2a-n.md | identical |
| zl.log | identical |
| it.log | identical |
| done.txt (line order ignored) | identical |
| raw/t380_IT2a-n.md (logged run) | identical |

## Every table number

Each cell is n, z, matched in-line 5th pct / median.

| Set | Text | Pairs | Kind | T380 | Replay | Same |
|---|---|---|---|---|---|---|
| ZL | Latin in the Voynich's lines | all | line break | 3311, 5.5, 3.7 / 5.5 | 3311, 5.5, 3.7 / 5.5 | yes |
| ZL | Latin in the Voynich's lines | unmarked | line break | 3311, 6.4, 3.7 / 5.4 | 3311, 6.4, 3.7 / 5.4 | yes |
| ZL | Latin, line-final letter written M | all | line break | 3311, 2.8, 3.8 / 5.5 | 3311, 2.8, 3.8 / 5.5 | yes |
| ZL | Latin, line-final letter written M | unmarked | line break | 1994, 3.8, 1.2 / 3.3 | 1994, 3.8, 1.2 / 3.3 | yes |
| ZL | Voynich A+B | all | line break | 3311, -1.5, 35.8 / 41.3 | 3311, -1.5, 35.8 / 41.3 | yes |
| ZL | Voynich A+B | unmarked | line break | 1302, -1.2, 16.9 / 20.6 | 1302, -1.2, 16.9 / 20.6 | yes |
| ZL | Voynich A+B | all | plant stem | 732, 1.6, 6.8 / 9.4 | 732, 1.6, 6.8 / 9.4 | yes |
| ZL | Voynich A+B | unmarked | plant stem | 419, 0.5, 4.2 / 6.4 | 419, 0.5, 4.2 / 6.4 | yes |
| ZL | Voynich A | all | line break | 1323, -1.2, 11.5 / 14.6 | 1323, -1.2, 11.5 / 14.6 | yes |
| ZL | Voynich A | unmarked | line break | 614, 0.6, 6.2 / 9.2 | 614, 0.6, 6.2 / 9.2 | yes |
| ZL | Voynich A | all | plant stem | 518, 0.9, 4.3 / 6.3 | 518, 0.9, 4.3 / 6.3 | yes |
| ZL | Voynich A | unmarked | plant stem | 289, -0.5, 1.5 / 3.8 | 289, -0.5, 1.5 / 3.8 | yes |
| ZL | Voynich B | all | line break | 1988, -0.7, 36.6 / 42.4 | 1988, -0.7, 36.6 / 42.4 | yes |
| ZL | Voynich B | unmarked | line break | 688, -1.1, 17.5 / 20.3 | 688, -1.1, 17.5 / 20.3 | yes |
| ZL | Voynich B | all | plant stem | 214, 2.5, 3.6 / 5.9 | 214, 2.5, 3.6 / 5.9 | yes |
| ZL | Voynich B | unmarked | plant stem | 130, 0.9, 2.7 / 4.7 | 130, 0.9, 2.7 / 4.7 | yes |
| IT | Latin in the Voynich's lines | all | line break | 3277, 4.5, 3.6 / 5.2 | 3277, 4.5, 3.6 / 5.2 | yes |
| IT | Latin in the Voynich's lines | unmarked | line break | 3277, 4.8, 3.1 / 5.2 | 3277, 4.8, 3.1 / 5.2 | yes |
| IT | Latin, line-final letter written M | all | line break | 3277, 2.8, 3.0 / 5.1 | 3277, 2.8, 3.0 / 5.1 | yes |
| IT | Latin, line-final letter written M | unmarked | line break | 1963, 3.0, 1.4 / 3.1 | 1963, 3.0, 1.4 / 3.1 | yes |
| IT | Voynich A+B | all | line break | 3277, -1.3, 35.3 / 38.8 | 3277, -1.3, 35.3 / 38.8 | yes |
| IT | Voynich A+B | unmarked | line break | 1281, -0.9, 15.4 / 18.0 | 1281, -0.9, 15.4 / 18.0 | yes |
| IT | Voynich A+B | all | plant stem | 769, 0.9, 6.3 / 8.3 | 769, 0.9, 6.3 / 8.3 | yes |
| IT | Voynich A+B | unmarked | plant stem | 445, 0.2, 3.4 / 5.9 | 445, 0.2, 3.4 / 5.9 | yes |
| IT | Voynich A | all | line break | 1304, -0.7, 9.2 / 12.3 | 1304, -0.7, 9.2 / 12.3 | yes |
| IT | Voynich A | unmarked | line break | 607, 0.8, 5.1 / 7.5 | 607, 0.8, 5.1 / 7.5 | yes |
| IT | Voynich A | all | plant stem | 556, 0.9, 3.7 / 5.8 | 556, 0.9, 3.7 / 5.8 | yes |
| IT | Voynich A | unmarked | plant stem | 320, 0.2, 1.5 / 3.3 | 320, 0.2, 1.5 / 3.3 | yes |
| IT | Voynich B | all | line break | 1973, 0.1, 34.9 / 39.8 | 1973, 0.1, 34.9 / 39.8 | yes |
| IT | Voynich B | unmarked | line break | 674, -0.0, 14.7 / 19.4 | 674, -0.0, 14.7 / 19.4 | yes |
| IT | Voynich B | all | plant stem | 213, 2.2, 3.1 / 5.0 | 213, 2.2, 3.1 / 5.0 | yes |
| IT | Voynich B | unmarked | plant stem | 125, 0.2, 2.3 / 4.3 | 125, 0.2, 2.3 / 4.3 | yes |

## Verdict lines

| Set | T380 | Replay |
|---|---|---|
| ZL | refuted: the junction stops at line breaks even where neither side is a positional form; the reset is the pen's | refuted: the junction stops at line breaks even where neither side is a positional form; the reset is the pen's |
| IT | control-failed | control-failed |

## F389's numbers

| F389 says | Set | Row | Column | F389 | Replay | Same |
|---|---|---|---|---:|---:|---|
| z -1.2 | ZL | Voynich A+B, unmarked, line break | z | -1.2 | -1.2 | yes |
| 1,302 pairs | ZL | Voynich A+B, unmarked, line break | n | 1302 | 1302 | yes |
| 5th pct 16.9 | ZL | Voynich A+B, unmarked, line break | 5th pct | 16.9 | 16.9 | yes |
| median 20.6 | ZL | Voynich A+B, unmarked, line break | median | 20.6 | 20.6 | yes |
| all pairs -1.5 | ZL | Voynich A+B, all, line break | z | -1.5 | -1.5 | yes |
| (35.8 / 41.3) | ZL | Voynich A+B, all, line break | 5th pct | 35.8 | 35.8 | yes |
| (35.8 / 41.3) | ZL | Voynich A+B, all, line break | median | 41.3 | 41.3 | yes |
| stems unmarked 419 | ZL | Voynich A+B, unmarked, plant stem | n | 419 | 419 | yes |
| z 0.5 (4.2 / 6.4) | ZL | Voynich A+B, unmarked, plant stem | z | 0.5 | 0.5 | yes |
| z 0.5 (4.2 / 6.4) | ZL | Voynich A+B, unmarked, plant stem | 5th pct | 4.2 | 4.2 | yes |
| z 0.5 (4.2 / 6.4) | ZL | Voynich A+B, unmarked, plant stem | median | 6.4 | 6.4 | yes |
| A unmarked 0.6 (6.2 / 9.2) | ZL | Voynich A, unmarked, line break | z | 0.6 | 0.6 | yes |
| A unmarked 0.6 (6.2 / 9.2) | ZL | Voynich A, unmarked, line break | 5th pct | 6.2 | 6.2 | yes |
| A unmarked 0.6 (6.2 / 9.2) | ZL | Voynich A, unmarked, line break | median | 9.2 | 9.2 | yes |
| B -1.1 (17.5 / 20.3) | ZL | Voynich B, unmarked, line break | z | -1.1 | -1.1 | yes |
| B -1.1 (17.5 / 20.3) | ZL | Voynich B, unmarked, line break | 5th pct | 17.5 | 17.5 | yes |
| B -1.1 (17.5 / 20.3) | ZL | Voynich B, unmarked, line break | median | 20.3 | 20.3 | yes |
| IT2a A+B unmarked -0.9 (15.4 / 18.0) | IT | Voynich A+B, unmarked, line break | z | -0.9 | -0.9 | yes |
| IT2a A+B unmarked -0.9 (15.4 / 18.0) | IT | Voynich A+B, unmarked, line break | 5th pct | 15.4 | 15.4 | yes |
| IT2a A+B unmarked -0.9 (15.4 / 18.0) | IT | Voynich A+B, unmarked, line break | median | 18.0 | 18.0 | yes |
| z 5.5 | ZL | Latin in the Voynich's lines, all, line break | z | 5.5 | 5.5 | yes |
| (unmarked 6.4) | ZL | Latin in the Voynich's lines, unmarked, line break | z | 6.4 | 6.4 | yes |
| all pairs to 2.8 | ZL | Latin, line-final letter written M, all, line break | z | 2.8 | 2.8 | yes |
| in-line 5th pct 3.8 | ZL | Latin, line-final letter written M, all, line break | 5th pct | 3.8 | 3.8 | yes |
| back to 3.8 | ZL | Latin, line-final letter written M, unmarked, line break | z | 3.8 | 3.8 | yes |
| (5th pct 1.2) | ZL | Latin, line-final letter written M, unmarked, line break | 5th pct | 1.2 | 1.2 | yes |
| unmarked 2.98 < 3 | IT | Latin, line-final letter written M, unmarked, line break | z unrounded | 2.98 | 2.9821 | yes |

Differences: 0
