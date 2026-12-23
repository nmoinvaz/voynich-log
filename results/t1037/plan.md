# T1037 plan: replay T385 on its committed scripts

Written before any replay run (nmoinvaz/voynich-log#640). The rule is the one in the issue.

## Scope

All ten T385 scripts, every arm and both transcriptions. No subset: the estimate is well under 1 hour.

## Inputs

| Argument | Value |
|---|---|
| REPO | `~/Source/voynich-research` at 816e49d (`voynich_20261028/data/ZL3b-n.txt`, `IT2a-n.txt`) |
| BIBLES | `~/Source/voynich-log/dl/bible` (Latin.xml, German.xml) |
| WORK | a scratch folder; T385 does not use it |
| DL | `~/Source/voynich-log/dl` (apicius) |

- Scripts and the local modules they import (77 files) and `results/t385/` are unchanged between 520c0aaa (last T385 commit) and origin/main.
- The T385 command line is not logged. The values above come from each script's usage line and the loaders. The IVTFF files in REPO and `dl/ivtff` are byte-identical.

## Commands

From the worktree root:

```
python3.14 -I -B scripts/t1037_timing.py REPO BIBLES WORK DL   # timing only, done
scripts/t1037_run.sh WORK                                      # the replay
python3.14 -I -B scripts/t1037_compare.py                      # comparison
```

`t1037_run.sh` runs, for each of `a_lists a1p_lists ax_minims b_jars bp_jars bx_list bx_otherlabels c_codenames cp_codenames cx_explore`, two at a time at nice -n 10:

```
python3.14 -I -B scripts/t385_<name>.py REPO BIBLES WORK DL results/t1037/replay/<name>.md
```

No old script is patched. Seeds are the ones inside the scripts.

## Measured step times

One small step per heavy loop, ZL only, scaled to the full count. No statistic was printed.

| Loop | Step (s) | Scaled (s) |
|---|---:|---:|
| a1 separator shuffles | 0.022 | 15 |
| a2 dependence draws | 0.043 | 174 |
| b, b', bx evaluate rows | 0.085 | 3 |
| c null draws | 0.146 | 17 |
| c' class deltas | 0.027 | 16 |
| Total | | 226 |

Expected run: about 4 to 8 minutes of one process.

## What is compared

- Each replayed file against `results/t385/`, byte for byte. Commit aa3a7c06 added rule blocks to some result files by hand, so those lines are expected to differ. Every other line must match.
- Every number in F403, F404 and F405 (their claim, effect and control fields) against the replayed files.
