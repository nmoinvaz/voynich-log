# T1013 plan: replay of T606

Issue #616. Written and committed before the replay run.

## Command

One run, the full task: seeds 980-984, A and B. Run from the worktree root.

```sh
PYTHONHASHSEED=0 timeout 3600 nice -n 10 uv run -q --no-project --with numpy python -P -s -B \
    scripts/t1013_run.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts \
    ~/Source/voynich-log/dl results/t1013/replay ~/Source/voynich-log/dl \
    > results/t1013/replay/run.log 2>&1
```

- `t606_pair_scorecard.py` is run unchanged from its own usage line. `scripts/t1013_run.py` only holds
  its pool of 2 to one worker.
- `-I` is not used: the script asserts that `PYTHONHASHSEED=0` is read from the environment.
- The six arguments follow the usage line, with the paths earlier replays use.
- The script reads T583's code from commit c19e0b4 (origin/sprite/t583).

## Expected run time

Import and setup 1.6 s, one seed 63.6 s (a timing call of `book(980)` with its output discarded).
Five seeds plus the Voynich pass: about 7 minutes. Under 1 hour, so no subset. Time cap 1 hour.

## Comparison

- Byte comparison of `t606.json`, `t606.md`, `controls.md`, `run.log` and `t606.svg` with `results/t606/`.
  The SVG footnote names the host and may differ.
- Each number in F687 checked against the replayed `t606.json`.

## Rule

As in the issue: supported if every decisive number reproduces exactly (or files are byte-identical),
refuted if one differs, undecided if the script cannot run.

## Amendment (before the second run)

The first run hit the 1 hour cap (exit 124) with seeds 980-983 done and 984 not. The cause is machine
load (load average 230-470), not the script: the worker got a few CPU minutes in the hour. Its partial
log and `controls.md` are kept in `replay_capped/`. The second run is the same command with
`timeout 14400`. Scope, seeds and rule are unchanged.

The second run was stopped about a minute after it started, before any output. It moves to the Mac
mini: the same command from a worktree of this branch, writing to `replay/`.
