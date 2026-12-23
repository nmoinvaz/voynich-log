## T1158: does T596 reproduce on a replay of its own scripts?

Verdict: **supported**. Every decisive number reproduces exactly, and the control fails again (1.7 SE against the 2 needed), so F669 stands as logged.

53 values in `controls.json`, 18 in `explain.json` and 23 quotes from `t596.md` and F669 were compared. Plan: `plan.md`. Replayed files: `replay/`.

### Files

| File | Result |
|---|---|
| `controls.json` | byte-identical |
| `controls.md` | byte-identical |
| `explain.json` | byte-identical |
| `t596.json` | differs only by the hand-added `exploratory` key, which equals the replayed `explain.json` |
| `t596.svg` | differs only in the footnote's host line |

- No committed script writes the `exploratory` key of `results/t596/t596.json`. Its values are those of `explain.json`.
- No replayed file is over 100 kB and no text is generated, so there is no `texts.sha256`.

### Commands

`scripts/t1158_run.sh SCRATCH`; the full command lines are in `plan.md`. No old script was changed or patched.

| Command | Exit | Time |
|---|---:|---:|
| controls | 0 | 16 s |
| explain | 0 | 2 s |
| plot | 0 | 0 s |
| all | 0 |  |
| `python3.14 -I -B scripts/t1158_compare.py` | 0 | |

### Numbers quoted in t596.md and F669

| Where | Quoted | From the replay | Same |
|---|---|---|---|
| t596.md table row | Unplanted, 1,330, 0.220, 0.286, -0.066, 0.023, -2.8 | Unplanted, 1,330, 0.220, 0.286, -0.066, 0.023, -2.8 | yes |
| t596.md table row | 2% joined, 1,490, 0.231, 0.284, -0.053, 0.021, -2.5 | 2% joined, 1,490, 0.231, 0.284, -0.053, 0.021, -2.5 | yes |
| t596.md table row | 5% joined, 1,737, 0.260, 0.287, -0.027, 0.022, -1.2 | 5% joined, 1,737, 0.260, 0.287, -0.027, 0.022, -1.2 | yes |
| t596.md table row | 2%, planted one-offs only (diagnostic), 201, 0.170, 0.284, -0.115, 0.058, -2.0 | 2%, planted one-offs only (diagnostic), 201, 0.170, 0.284, -0.115, 0.058, -2.0 | yes |
| t596.md table row | 5%, planted one-offs only (diagnostic), 482, 0.191, 0.287, -0.096, 0.035, -2.8 | 5%, planted one-offs only (diagnostic), 482, 0.191, 0.287, -0.096, 0.035, -2.8 | yes |
| t596.md table row | 2%, 250, 98.5%, +0.013, 0.023, +0.5, reported only | 2%, 250, 98.5%, +0.013, 0.023, +0.5, reported only | yes |
| t596.md table row | 5%, 625, 99.4%, +0.039, 0.023, +1.7, **fail** | 5%, 625, 99.4%, +0.039, 0.023, +1.7, **fail** | yes |
| t596.md table row | All joins, 625, 0.311, 0.287 | All joins, 625, 0.311, 0.287 | yes |
| t596.md table row | Joins that are one-offs, 482, 0.200, 0.287 | Joins that are one-offs, 482, 0.200, 0.287 | yes |
| t596.md table row | Other joins, 143, 0.613, 0.287 | Other joins, 143, 0.613, 0.287 | yes |
| t596.md verdict | toward 0 by 1.7 SE | toward 0 by 1.7 SE | yes |
| t596.md prose | it finds the true join in 99% of them | it finds the true join in 99% of them | yes |
| t596.md prose | D is -0.096 | D is -0.096 | yes |
| t596.md prose | (0.280, 0.174, 0.615) | (0.280, 0.174, 0.615) | yes |
| t596.md prose | D stands 2.8 SE from 0 at 5% | D stands 2.8 SE from 0 at 5% | yes |
| t596.md prose | D -0.066, 2.8 SE below 0 | D -0.066, 2.8 SE below 0 | yes |
| t596.md prose | E at S's size within 0.02 of E | largest gap 0.0174 | yes |
| F669 claim | by 1.7 SE against the 2 needed (0.5 SE at 2%) | by 1.7 SE against the 2 needed (0.5 SE at 2%) | yes |
| F669 claim | carry excess .200 at the cut, below the across-space .287 | carry excess .200 at the cut, below the across-space .287 | yes |
| F669 claim | the 143 planted joins that recur carry .613 | the 143 planted joins that recur carry .613 | yes |
| F669 evidence | 1,330 split one-offs, S .220, E .286, D -.066 (SE .023) | 1,330 split one-offs, S .220, E .286, D -.066 (SE .023) | yes |
| F669 evidence | 5%: 1,737, D -.027 (SE .022) | 5%: 1,737, D -.027 (SE .022) | yes |
| F669 evidence | D -.115 at 2%, -.096 at 5% | D -.115 at 2%, -.096 at 5% | yes |

### controls.json

| Number | T596 | Replay | Same |
|---|---:|---:|---|
| pass | False | False | yes |
| texts / unplanted / n | 1330 | 1330 | yes |
| texts / unplanted / multi | 0.21203007518796993 | 0.21203007518796993 | yes |
| texts / unplanted / spaces | 12503 | 12503 | yes |
| texts / unplanted / S | 0.2199889471559034 | 0.2199889471559034 | yes |
| texts / unplanted / E | 0.28588540976541044 | 0.28588540976541044 | yes |
| texts / unplanted / D | -0.06589646260950704 | -0.06589646260950704 | yes |
| texts / unplanted / SE | 0.023361483886102576 | 0.023361483886102576 | yes |
| texts / unplanted / E_at_n | 0.2833101285091141 | 0.2833101285091141 | yes |
| texts / 2% / n | 1490 | 1490 | yes |
| texts / 2% / multi | 0.17785234899328858 | 0.17785234899328858 | yes |
| texts / 2% / spaces | 11874 | 11874 | yes |
| texts / 2% / S | 0.2312219597352869 | 0.2312219597352869 | yes |
| texts / 2% / E | 0.28429123636836195 | 0.28429123636836195 | yes |
| texts / 2% / D | -0.05306927663307506 | -0.05306927663307506 | yes |
| texts / 2% / SE | 0.02141854896479901 | 0.02141854896479901 | yes |
| texts / 2% / E_at_n | 0.2802019331146021 | 0.2802019331146021 | yes |
| texts / 2% planted only / n | 201 | 201 | yes |
| texts / 2% planted only / multi | 0.024875621890547265 | 0.024875621890547265 | yes |
| texts / 2% planted only / spaces | 11874 | 11874 | yes |
| texts / 2% planted only / S | 0.16965636344483284 | 0.16965636344483284 | yes |
| texts / 2% planted only / E | 0.28429123636836195 | 0.28429123636836195 | yes |
| texts / 2% planted only / D | -0.11463487292352911 | -0.11463487292352911 | yes |
| texts / 2% planted only / SE | 0.05811771443960089 | 0.05811771443960089 | yes |
| texts / 2% planted only / E_at_n | 0.2669328569032635 | 0.2669328569032635 | yes |
| texts / 5% / n | 1737 | 1737 | yes |
| texts / 5% / multi | 0.15716753022452504 | 0.15716753022452504 | yes |
| texts / 5% / spaces | 10961 | 10961 | yes |
| texts / 5% / S | 0.25983561545524775 | 0.25983561545524775 | yes |
| texts / 5% / E | 0.28669494530326917 | 0.28669494530326917 | yes |
| texts / 5% / D | -0.026859329848021418 | -0.026859329848021418 | yes |
| texts / 5% / SE | 0.021638586294386607 | 0.021638586294386607 | yes |
| texts / 5% / E_at_n | 0.2837419959926126 | 0.2837419959926126 | yes |
| texts / 5% planted only / n | 482 | 482 | yes |
| texts / 5% planted only / multi | 0.06016597510373444 | 0.06016597510373444 | yes |
| texts / 5% planted only / spaces | 10961 | 10961 | yes |
| texts / 5% planted only / S | 0.19053874341438823 | 0.19053874341438823 | yes |
| texts / 5% planted only / E | 0.28669494530326917 | 0.28669494530326917 | yes |
| texts / 5% planted only / D | -0.09615620188888094 | -0.09615620188888094 | yes |
| texts / 5% planted only / SE | 0.0345517805726727 | 0.0345517805726727 | yes |
| texts / 5% planted only / E_at_n | 0.2776673568214168 | 0.2776673568214168 | yes |
| doses / 2% / joins | 250 | 250 | yes |
| doses / 2% / spots | 12503 | 12503 | yes |
| doses / 2% / own | 201 | 201 | yes |
| doses / 2% / cut_is_join | 0.9850746268656716 | 0.9850746268656716 | yes |
| doses / 2% / shift | 0.012827185976431982 | 0.012827185976431982 | yes |
| doses / 2% / se | 0.023361483886102576 | 0.023361483886102576 | yes |
| doses / 5% / joins | 625 | 625 | yes |
| doses / 5% / spots | 12503 | 12503 | yes |
| doses / 5% / own | 482 | 482 | yes |
| doses / 5% / cut_is_join | 0.9937759336099585 | 0.9937759336099585 | yes |
| doses / 5% / shift | 0.03903713276148563 | 0.03903713276148563 | yes |
| doses / 5% / se | 0.023361483886102576 | 0.023361483886102576 | yes |

### explain.json

| Number | T596 | Replay | Same |
|---|---:|---:|---|
| 2% / all joins / n | 250 | 250 | yes |
| 2% / all joins / excess | 0.28022368818205223 | 0.28022368818205223 | yes |
| 2% / all joins / E | 0.28429123636836195 | 0.28429123636836195 | yes |
| 2% / joins that are one-offs / n | 201 | 201 | yes |
| 2% / joins that are one-offs / excess | 0.17443565021087737 | 0.17443565021087737 | yes |
| 2% / joins that are one-offs / E | 0.28429123636836195 | 0.28429123636836195 | yes |
| 2% / other joins / n | 49 | 49 | yes |
| 2% / other joins / excess | 0.6152605477701731 | 0.6152605477701731 | yes |
| 2% / other joins / E | 0.28429123636836195 | 0.28429123636836195 | yes |
| 5% / all joins / n | 625 | 625 | yes |
| 5% / all joins / excess | 0.31085713704310475 | 0.31085713704310475 | yes |
| 5% / all joins / E | 0.28669494530326917 | 0.28669494530326917 | yes |
| 5% / joins that are one-offs / n | 482 | 482 | yes |
| 5% / joins that are one-offs / excess | 0.20004800089125174 | 0.20004800089125174 | yes |
| 5% / joins that are one-offs / E | 0.28669494530326917 | 0.28669494530326917 | yes |
| 5% / other joins / n | 143 | 143 | yes |
| 5% / other joins / excess | 0.6125164610307664 | 0.6125164610307664 | yes |
| 5% / other joins / E | 0.28669494530326917 | 0.28669494530326917 | yes |
