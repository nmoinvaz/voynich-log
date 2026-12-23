# T1235: does T802 reproduce on a replay of its own scripts?

**Verdict: supported.** `scripts/t802_audit.py`, unchanged, returns `items.csv`, `checks.json` and `zl_alone.csv` byte for byte. All 156 compared values are equal, including every count and finding list in F904.

Plan: [plan.md](plan.md), pushed at bd2ebf93 before the audit ran. Full replay, no subset. No old script patched, no solver call, no seed, no drift.

## Commands and exit codes

Run from the worktree root on voynich-macmini-i480-me (python3.14), with `R=$HOME/Source/voynich-research; D=$HOME/Source/voynich-log/dl`.

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1235_time.py $R $D/bible $PWD/scripts $D $PWD/results/t1235/modules.txt` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t802_audit.py $R $D/bible $PWD/scripts $D $PWD/results/t1235/replay > results/t1235/audit.log` | 0 |
| `cmp results/t802/items.csv results/t1235/replay/items.csv` | 0 |
| `cmp results/t802/checks.json results/t1235/replay/checks.json` | 0 |
| `cmp results/t802/zl_alone.csv results/t1235/replay/zl_alone.csv` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1235_compare.py > results/t1235/compare.log` | 0 |
| the compare on a scratch copy with `checks.json` L1 agree changed from 4005 to 4004 (expected to fail) | 1 |

The audit took 0.18 s. The compare exited 1 twice before the run above. The first was a crash in my script on a table header. The second reported the two cases in Notes 1 and 2 as differences; I then pointed the script at `counts.csv` for the first and compared task numbers without the letter suffix for the second. No old file or replayed file changed between those runs.

No replayed file is over 100 kB, so all three are committed and there is no `texts.sha256`.

## Notes

1. F822's IT2a subset count, 4 / 120, is in T802's README but in no T802 output. `zl_alone.csv` takes only T793's flags above 5%, and this one is 3.3%. It matches `results/t793/counts.csv`.
2. T802's ZL-alone table writes F478's task as T422b. Its `items.csv` and per-item table write T422.
3. The classification of each finding (arm, gap source, file:line) is typed into the script. The replay reproduces it by construction and does not check it against the old code. What it does recompute: the loaders' first gaps against T793's alignment, T793's change counts and the tallies.
4. Line references in T802's prose were not compared. The per-item chain strings were.

## Compared values

Full rows, with the chain strings: [compare.md](compare.md).

| Where | Value | T802 | Replay | Equal |
|---|---|---|---|---|
| file | items.csv sha256 | 20ec3e0f0917679a | 20ec3e0f0917679a | yes |
| file | checks.json sha256 | d3c7164c6c7ab8aa | d3c7164c6c7ab8aa | yes |
| file | zl_alone.csv sha256 | c287806945fc9115 | c287806945fc9115 | yes |
| README call | own-marks findings, of | 24, 33 | 24, 33 | yes |
| README call | on ZL's gaps alone | 9 | 9 | yes |
| README counts | T793 flagged findings | 37 | 37 | yes |
| README counts | findings audited, producing tasks | 33, 26 | 33, 26 | yes |
| README counts table | own marks: count | 23 | 23 | yes |
| README counts table | own marks: findings | F337, F343, F350, F353, F382, F383, F389, F391, F434, F467, F496, F498, F507, F513, F514, F516, F518, F809, F824, F828, F840, F871, F876 | F337, F343, F350, F353, F382, F383, F389, F391, F434, F467, F496, F498, F507, F513, F514, F516, F518, F809, F824, F828, F840, F871, F876 | yes |
| README counts table | mixed: count | 1 | 1 | yes |
| README counts table | mixed: findings | F462 | F462 | yes |
| README counts table | ZL positions: count | 1 | 1 | yes |
| README counts table | ZL positions: findings | F822 | F822 | yes |
| README counts table | no or partial arm: count | 8 | 8 | yes |
| README counts table | no or partial arm: findings | F361, F454, F478, F790, F818, F829, F833, F855 | F361, F454, F478, F790, F818, F829, F833, F855 | yes |
| README counts table | total | 33 | 33 | yes |
| README counts | ZL-alone count, rest | 9, 24 | 9, 24 | yes |
| README counts | ZL-alone findings | F361, F454, F478, F790, F818, F822, F829, F833, F855 | F361, F454, F478, F790, F818, F822, F829, F833, F855 | yes |
| README loaders | L1 lines, agree, differ, one-sided | 4023, 4005, 18, 0 | 4023, 4005, 18, 0 | yes |
| README loaders | L2 lines, agree, differ | 4117, 4117, 0 | 4117, 4117, 0 | yes |
| README loaders | L2 clean P0/P1 agree, of | 3894, 3894 | 3894, 3894 | yes |
| README loaders | T793 lines covered by L2 | 636 | 636 | yes |
| README loaders | L3 lines, agree, differ | 4023, 4023, 0 | 4023, 4023, 0 | yes |
| README loaders | off-by-one lines | 18 | 18 | yes |
| T797 source.json | L1 lines, first-gap lines, agree, differ, one-sided | 4023, 626, 4005, 18, 0 | 4023, 626, 4005, 18, 0 | yes |
| T797 source.json | differing loci | 18 loci | 18 loci | yes |
| README ZL-alone table | findings | F361, F454, F478, F790, F818, F822, F829, F833, F855 | F361, F454, F478, F790, F818, F822, F829, F833, F855 | yes |
| README ZL-alone table | F361 task number | T339 | T339 | yes |
| README ZL-alone table | F361 junction-B/screen IT2a, CD2a, RF1b-e | 38 / 214, 105 / 214, 28 / 214 | 38 / 214, 105 / 214, 28 / 214 | yes |
| README ZL-alone table | F454 task number | T389 | T389 | yes |
| README ZL-alone table | F454 junction/panel IT2a, CD2a, RF1b-e | 132 / 732, 407 / 732, 108 / 732 | 132 / 732, 407 / 732, 108 / 732 | yes |
| README ZL-alone table | F478 task number | T422 | T422 | yes |
| README ZL-alone table | F478 stem-space/input IT2a, CD2a, RF1b-e | 107 / 578, 322 / 578, 105 / 578 | 107 / 578, 322 / 578, 105 / 578 | yes |
| README ZL-alone table | F790 task number | T646 | T646 | yes |
| README ZL-alone table | F790 junction/panel IT2a, CD2a, RF1b-e | 132 / 732, 407 / 732, 108 / 732 | 132 / 732, 407 / 732, 108 / 732 | yes |
| README ZL-alone table | F818 task number | T729 | T729 | yes |
| README ZL-alone table | F818 double/reference IT2a, CD2a, RF1b-e | 149 / 452, 298 / 452, 140 / 452 | 149 / 452, 298 / 452, 140 / 452 | yes |
| README ZL-alone table | F822 task number | T732 | T732 | yes |
| README ZL-alone table | F822 mapped/input IT2a, CD2a, RF1b-e | 42 / 172, 116 / 172, 32 / 172 | 42 / 172, 116 / 172, 32 / 172 | yes |
| README ZL-alone table | F829 task number | T739 | T739 | yes |
| README ZL-alone table | F829 double/control IT2a, CD2a, RF1b-e | 149 / 452, 298 / 452, 140 / 452 | 149 / 452, 298 / 452, 140 / 452 | yes |
| README ZL-alone table | F833 task number | T734 | T734 | yes |
| README ZL-alone table | F833 junction/panel IT2a, CD2a, RF1b-e | 132 / 732, 407 / 732, 108 / 732 | 132 / 732, 407 / 732, 108 / 732 | yes |
| README ZL-alone table | F855 task number | T757 | T757 | yes |
| README ZL-alone table | F855 junction/panel IT2a, CD2a, RF1b-e | 132 / 732, 407 / 732, 108 / 732 | 132 / 732, 407 / 732, 108 / 732 | yes |
| README ZL-alone notes (T793 counts.csv) | F822 mapped-three IT2a, CD2a, RF1b-e | 4, 120, 82, 120, 16, 120 | 4, 120, 82, 120, 16, 120 | yes |
| README ZL-alone notes | F478 margin CD2a | 206, 477 | 206, 477 | yes |
| README per-item table | findings in order | F337, F343, F350, F353, F361, F382, F383, F389, F391, F434, F454, F462, F467, F478, F496, F498, F507, F513, F514, F516, F518, F790, F809, F818, F822, F824, F828, F829, F833, F840, F855, F871, F876 | F337, F343, F350, F353, F361, F382, F383, F389, F391, F434, F454, F462, F467, F478, F496, F498, F507, F513, F514, F516, F518, F790, F809, F818, F822, F824, F828, F829, F833, F840, F855, F871, F876 | yes |
| F904 claim | findings audited | 33 | 33 | yes |
| F904 claim | own-marks findings | 23 | 23 | yes |
| F904 claim | rest on ZL's gaps alone | nine | nine | yes |
| F904 claim | no or partial arm findings | F361, F454, F478, F790, F818, F829, F833, F855 | F361, F454, F478, F790, F818, F829, F833, F855 | yes |
| F904 claim | read at ZL's positions | F822 | F822 | yes |
| F904 claim | F462 is the mixed finding | F462 | F462 | yes |
| F904 numbers | producing tasks, own marks | 26, 23 | 26, 23 | yes |
| F904 numbers | own-marks findings | F337, F343, F350, F353, F382, F383, F389, F391, F434, F467, F496, F498, F507, F513, F514, F516, F518, F809, F824, F828, F840, F871, F876 | F337, F343, F350, F353, F382, F383, F389, F391, F434, F467, F496, F498, F507, F513, F514, F516, F518, F809, F824, F828, F840, F871, F876 | yes |
| F904 numbers | F462 own-mark items, space items | 2, 4, 6, 8, 1, 3, 5, 7 | 2, 4, 6, 8, 1, 3, 5, 7 | yes |

Per-item table (T802 and replay values are the same where Equal is yes):

| Finding | Task, arm, loader | T793 IT2a changed | File:line chain | Equal |
|---|---|---|---|---|
| F337 | T328, yes, L1 | 132/732 (junction) | same text | yes |
| F343 | T343, yes, L1 | 149/452 (double) | same text | yes |
| F350 | T348, yes, L1 | 149/452 (double) | same text | yes |
| F353 | T357, yes, L1 | 149/452 (double) | same text | yes |
| F361 | T339, no, - | 38/214 (junction-B) | same text | yes |
| F382 | T374, yes, L1 | 125/701 (after-form) | same text | yes |
| F383 | T375, yes, L1 | 125/701 (after-form) | same text | yes |
| F389 | T380, yes, L1 | 132/732 (junction) | same text | yes |
| F391 | T375, yes, L1 | 125/701 (after-form) | same text | yes |
| F434 | T410, yes, L1 | 132/732 (junction) | same text | yes |
| F454 | T389, no, - | 132/732 (junction) | same text | yes |
| F462 | T414, yes (mixed), L1 (boot) / - | 132/732 (junction) | same text | yes |
| F467 | T414, yes, L1 | 122/686 (before-form) | same text | yes |
| F478 | T422, no, - | 107/578 (stem-space) | same text | yes |
| F496 | T434, yes, L2 | 103/599 (clean-after) | same text | yes |
| F498 | T434, yes, L2 | 119/682 (clean-before) | same text | yes |
| F507 | T434, yes, L2 | 103/599 (clean-after) | same text | yes |
| F513 | T439, yes, L2 | 162/953 (neighbor) | same text | yes |
| F514 | T439, yes, L2 | 209/525 (fit) | same text | yes |
| F516 | T439, yes, L2 | 103/599 (clean-after) | same text | yes |
| F518 | T439, yes, L2 | 119/682 (clean-before) | same text | yes |
| F790 | T646, no, - | 132/732 (junction) | same text | yes |
| F809 | T691, yes, L1 | 132/732 (junction) | same text | yes |
| F818 | T729, no, - | 149/452 (double) | same text | yes |
| F822 | T732, yes (at ZL's positions), - | 42/172 (mapped) | same text | yes |
| F824 | T736, yes, L1 | 149/452 (double) | same text | yes |
| F828 | T738, yes, L1 | 78/407 (segment-last-A) | same text | yes |
| F829 | T739, partly, - | 149/452 (double) | same text | yes |
| F833 | T734, no, - | 132/732 (junction) | same text | yes |
| F840 | T730, yes, L1 | 15/47 (unsplit) | same text | yes |
| F855 | T757, no, - | 132/732 (junction) | same text | yes |
| F871 | T779, yes, L1 | 28/181 (after-ch-sh) | same text | yes |
| F876 | T763, yes, L1 | 132/733 (numeric) | same text | yes |
