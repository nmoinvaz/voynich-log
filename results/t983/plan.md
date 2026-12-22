# T983 plan: replay T580

Written before any replay run. Rule: issue #586.

## Commands

From the worktree root:

```sh
sh scripts/t983_replay.sh
```

It runs `scripts/t580_soft_cap_run_on.py` unchanged in its three stages (`controls`, `grid`, `verdict`) with the
arguments of its usage line, `PYTHONHASHSEED=0`, `python3 -P -s -B`, its own seeds (fit 480-482, verdict 900-904), then
`scripts/t580_report.py`. Output goes to `results/t983/replay/t580/`, never to `results/t580/`.

- `scripts/t983_run.py` holds the two-worker pool to one worker.
- `python3 -I` is not used: the script asserts that the environment is read.
- `results/t983/replay/t572` and `t579` are links to the logged folders, which the report reads beside its output.
- `reading.md` is copied from the logged folder: the report appends this hand-written text to `t580.md`.
- Time cap: 2,400 s per stage.

## Expected run time

`scripts/t983_time.py` on one text (x .25, p_h .05, B seed 480), printing seconds only: setup 1.6 s, one text 10.3 s.
31 texts (3 controls, 18 fit, 10 verdict) come to about 6 minutes, 10 with overhead. Under 1 hour, so the full replay
runs and no subset is declared.

## What is compared

- Every number in `results/t580/t580.md` and in row F650.
- The logged files: `controls.json`, `controls.md`, `grid.json`, `verdict.json`, `t580.json`, `t580.md`, `t580.svg`, `run.log`.
- The ten verdict texts on main and the fit-grid texts on branch `agent/t580-soft-cap` (a76fcb1).
