# T1215 · Does T742 reproduce on a replay of its own scripts?

Written before any run of T742's phases on the manuscript files. Issue #818; findings row F837.

## Commands

`sh scripts/t1215_run.sh`, one process at `nice -n 10`. It runs from `~/Source/voynich-research`
(commit 816e49d), with `WT` this worktree, `DL=~/Source/voynich-log/dl`,
`OUT=WT/results/t1215/replay` and
`PY = uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -I -B -u`:

| Step | Command |
|---|---|
| fixture | `PY WT/scripts/t742_pairs.py . DL/bible WT/scripts DL OUT fixture` |
| pre | same, `pre` |
| freeze | same, `freeze` |
| score | same, `score` |
| report | same, `report` |
| graph | `PY WT/scripts/t1215_graph.py` |

Seeds are the script's own (742). Each step's stdout goes to `OUT/<step>.log`, its exit code and
seconds to `OUT/exit_codes.tsv`. Then `python3.14 -I -B scripts/t1215_compare.py` compares.

## Changed or added files

* `scripts/t1215_graph.py`: `t742_graph.py` with one `sed` change, the output folder
  `results/t742` -> `results/t1215/replay`.
* `scripts/t1215_run.sh`, `scripts/t1215_compare.py`: new wrapper and comparison.
* `OUT/plan.md` is a copy of `results/t742/plan.md`. `score` and `freeze` hash it.
* No old script is changed.

## Run time

Measured on synthetic rows only: import and reader fixture 0.16 s; one 10,000-draw null on 3,311
made-up rows 3.51 s. The phases run about a dozen such nulls plus 100 plant trials and five
bootstraps, so the whole replay should take 1 to 3 minutes. No subset: the full replay runs.

## Versions and inputs

* Ledger checkout: origin/main c82b44d0 before this task's commits. Solver commit 73d38a1c, built
  with `cargo build --release`; `VOYNICH_APPROX` unset. T742 calls no solver.
* Python 3.14.10, numpy 2.5.5. T742 recorded neither.
* No script imports `t156_161.py`, so no drift value is involved.

| sha256 | File under DL/ivtff |
|---|---|
| bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc | ZL3b-n.txt |
| 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 | IT2a-n.txt |
| b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f | GC2a-n.txt |
| a1460a05ff610a406e62b4095a8f8e88c04653c1ef4aa5ad6428ddb1ac01fe06 | FG2a-n.txt |
| edc18e6de699c50d575925d4f469685ccbbe22c9755b9b8a3b002f83253cbde5 | CD2a-n.txt |

## What is compared

* Byte for byte: `controls.json`, `pre.json`, `score.json`, `t742.md`, `pre.log`, `score.log`,
  `report.log`.
* `freeze.txt`: the four hash lines. The first line holds a time stamp and must differ.
* `t742.svg`: byte for byte after the host description in the footnote is masked. T742 drew it on
  an AMD EPYC machine.
* Every number in F837's row, against the replayed JSON.

## Verdict rule (from the issue)

Supported if every decisive number reproduces exactly or files are byte-identical. Refuted if a
decisive number differs. Undecided if a script cannot run. All numbers above are decisive.
