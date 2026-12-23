# T1140 plan: replay T451

Written before the replay run. Verdict rule: issue #743.

Script: `scripts/t451_label_names.py`, unchanged. Solver not used (solver at 73d38a1c, not built).
Multiprocessing: T451 imports only the `labels` function from T390, so no pool starts.

## Inputs

* Research checkout `~/Source/voynich-research` at 816e49d8 (REPO).
* DL: a scratch folder of symlinks to `~/Source/voynich-log/dl`, plus `t451_plants/` and `t451_stars/`.
  Those two were never copied into the ledger. They were fetched again from the URLs in
  `results/t451/sources.md`; all three sha256 equal the logged values. Not committed.

## Command

Seed 451 is fixed in the script. Run from the research checkout, as `REPORT.md` states:

    nice -n 10 uv run -q --no-project --with numpy python -I -B -u \
      $WT/scripts/t451_label_names.py . $DL/bible $WT/scripts $DL $WT/results/t1140/replay

`$WT` is this worktree. Cap: 1200 s.

## Run time

Imports, Latin Bible load and Timm load take 0.8 s. The logged full run took under a minute.
Full replay, no subset.

## Compared

`controls.md` and `t451.md` byte for byte, `run.log` (stdout), and every number in `REPORT.md`,
`sources.md` and F547.
