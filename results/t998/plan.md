# T998 plan: replay T375

Written before any replay run. Two smoke runs (ZL3b-n, 5 and 50 draws) were made only for timing; their output was not read.

## Inputs
- Worktree of origin/main at 9b0e396a. `scripts/t375_final_forms.py` and its imports are unchanged since da176f21.
- Data: `~/Source/voynich-research/voynich_20261028/data/{ZL3b-n,IT2a-n}.txt`.
- The `.md` files and `zl.log`/`it.log` come from the script before the review fix (686ca25c). It is extracted unchanged from
  git as `scripts/t998_t375_final_forms_686ca25c.py`. It imports the current `t374_end_knows.py`, which differs from the
  one of that date only in a verdict string that T375 does not use.
- Seeds and draws are the scripts' own: `Random(375)`, 500 draws.

## Commands
`S` is `results/t998/replay`, `R` is `~/Source/voynich-research`, `D` is `~/Source/voynich-log/dl`.
`py` is `nice -n 10 uv run -q --no-project --with numpy python -I -B`.

For `T` in ZL3b-n, IT2a-n:

    py scripts/t375_final_forms.py R x x D voynich_20261028/data/T.txt S/t375_T.corrected.md > S/T.fix.log
    py scripts/t998_t375_final_forms_686ca25c.py R x x D voynich_20261028/data/T.txt S/t375_T.md > S/T.first.log

## Time
50 draws took 14 s of CPU and 5 draws 5 s, so one run is about 2 min of CPU and four about 7. Load on the machine was 77,
so wall time may be several times that. No subset: the full replay runs. Cap: 90 min a run.

## Scope and verdict
- Compared: the four `.md` files and four logs, byte for byte, and every number in F383, F388 and F391 that a committed
  T375 script prints.
- Some logged numbers have no committed T375 script: the controls quoted in F383, F391 and tasks.csv (plain Latin, planted
  M), and most of F388 (partners l, iin, in, n, s, y on 607 words; the A and B splits; the p/f shares).
- Verdict: refuted if a scripted decisive number differs. Supported only if every decisive number of the three rows is
  produced by a committed script and reproduces. Otherwise undecided, naming what is missing. F388's decisive numbers are
  the partner shares (r, l, iin, both readings).

## Beside (does not decide)
`scripts/t998_f388.py` imports the unchanged T375 and T376 functions and recomputes F388's shares. Two populations,
both fixed here: (a) `undo()`'s line-final words (paragraph ends left out); (b) all line-final words of two or more glyphs,
paragraph ends included. p/f shares use `t376.swaps`. No other variant will be tried.
