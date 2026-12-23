# T1151 plan: replay T502

Written before any replay run. Full replay, no subset: 215 runs at about 4 s each, about 20 minutes
with one worker (timed: setup 5.4 s, one B run 4.1 s wall; only times were printed).

## Commands

From a scratch folder `$S` holding `res/t502/` (output) and links `res/t500`, `res/t486` to the
committed `results/t500`, `results/t486` (the script reads them next to its output folder).
`W` is this worktree, `R` is ~/Source/voynich-research, `DL` is ~/Source/voynich-log/dl.

    nice -n 10 uv run -q --no-project --with numpy python -I -B \
      $W/scripts/t1151_one_worker.py $W/scripts/t502_shared_heads.py $R $DL/bible $S/work $DL $S/res/t502
    (same) ... $S/res/t502 spread

Stdout and stderr go to `t502.log`, `t502.err`, `t502_spread.log`, `t502_spread.err`, as T502 kept them.
Seeds are the script's own (455-459; chart seeds t486-4861..4865). The script's pool of 4 is held to 1.
No solver is called (solver at 73d38a1c, unused). numpy only is added.

## Compared

- Every output file against `results/t502/` byte for byte: md, json, logs, stderr, lines.jsonl, layout.json.
- Every number in F622 and `results/t502/t502.md`, `spread.md`.

Vocabulary drift rho and p (the walk's -0.01, p 0.542) go through `t156_161.js`, which sums over a set,
so their last digits can move with Python's hash seed. They are not decisive; F622 rests only on drift
being missed. The verdict rule is the issue's.
