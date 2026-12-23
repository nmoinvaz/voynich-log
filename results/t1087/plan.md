# T1087 plan: replay T590 on its own committed scripts

Issue #690. Written before any T590 output was regenerated. The rule is the issue's and is fixed.

## What is replayed

The full T590 run, no subset: `scripts/t590_section_leaves.py` stages `pages`, `controls`, `grid`, `verdict`, then
`scripts/t590_report.py`. Seeds and arguments are the script's own (fit 480-482, verdict 950-954, control T581 B 910).

The old scripts are unchanged and need no patched copy.

| File | Use |
|---|---|
| `scripts/t1087_run.sh` | wrapper: runs the five steps, records exit codes and seconds |
| `scripts/t1087_time.py` | timed one generation before this plan |
| `scripts/t1087_compare.py` | written after the run; compares every number and file |

## Commands

Run as `scripts/t1087_run.sh SCRATCH`. It runs from `~/Source/voynich-research` (816e49d), with
`L=~/Source/voynich-log/dl`, `W` the worktree and `O=$W/results/t1087/replay`:

```
PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B $W/scripts/t590_section_leaves.py . $L/bible SCRATCH/work $L $O $L pages
... same ... controls
... same ... grid
... same ... verdict
nice -n 10 python3.14 -I -B $W/scripts/t590_report.py $O
```

`-I` is not used for T590 itself because it asserts `PYTHONHASHSEED=0`. The script's own pool holds 2 processes.

## Run time

One section B text, generated and measured: 5.4 s, plus 0.8 s setup (`t1087_time.py`). The run makes 59 texts, so about
6 minutes of one process and 3 to 4 minutes with 2. Under the 1 hour limit.

## Solver

T590 calls no solver. The build was still made: `cargo build --release` in `solver/`, last solver commit 73d38a1c, whose
`solver/` is identical to 0edb968c. `VOYNICH_APPROX` is unset.

## Compared against

- Every file in `results/t590/`: byte for byte, and number by number for the JSON and Markdown files.
- The 48 grid texts and layouts on `agent/t590-section-leaves` at 7b5f1af: byte for byte.
- Every number in findings row F662 and in T590's `tasks.csv` row.

`plan.md`, `reading.md` and `TEXTS.md` in `results/t590/` are hand-written, so no run makes them. `t590.md` ends with
`reading.md`; the replayed report is compared without that tail. The graph's footnote names the host, so `t590.svg` is
compared with that line set aside.

Files over 100 kB are not committed. `replay/texts.sha256` lists them.

## Verdict

As filed: supported if every decisive number reproduces exactly (or files are byte-identical), refuted if a decisive
number differs, undecided if a script cannot run.
