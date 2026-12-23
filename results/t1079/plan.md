# T1079: does T582 reproduce on a replay of its own scripts?

Rule: issue #682. Replay of T582 (F672). No decoding of the manuscript.

## Commands

From the worktree root, with `R=$HOME/Source/voynich-research`, `D=$HOME/Source/voynich-log/dl`
and `W` a scratch directory:

    nice -n 10 python3.14 -I -B scripts/t582_vocab.py $R $D/bible $W $D results/t1079/replay count > results/t1079/replay/count.log
    scripts/t1079_run.sh $W

`t1079_run.sh` runs `check`, `run` and `final` through `scripts/t1079_wrap.py`, in that order, and
writes each mode's output to `results/t1079/replay/<mode>.log`, with exit codes in `steps.log`.

The wrapper runs `t582_vocab.py` unchanged. It caps the script's `Pool(4)` at 2 processes and uses
fork, because the workers read a global that is set under `__main__`. Seeds and draws are the
script's own.

## Time

`count` (the small step, done before this plan): 0.96 s real, 0.93 s user, exit 0, on the macmini
at load average 17. `run` scores 40 layouts. The full replay should take under 2 minutes, so it
runs in full, with no subset.

## Data

- `$R` at 816e49d; its `ZL3b-n.txt` has the same SHA-256 as `$D/ivtff/ZL3b-n.txt`
  (bf5b6d4a...). `$D/bible/Latin.xml` is 5bba9f75....
- No script that T582 imports differs between 19148a4a (T582's commit) and origin/main.
- Python 3.14.10. T582 ran on voynich-sprite1.

## Compare

- `arms.json`, `t582.json`, `t582.md`, `check.log`, `run.log`, `final.log`: bytes, then every
  number if the bytes differ.
- `count.log` against the pair-count table in T582's `plan.md`.
- Every number in the F672 row of `findings.csv`.

Verdict as in the issue: supported if every decisive number reproduces exactly, refuted if one
differs, undecided if a script cannot run.
