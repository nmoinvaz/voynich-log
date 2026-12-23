# T1095 plan: replay of T677 (F767)

Written before any replay output. Machine: coordinator Mac, 1 process, nice 10.

## Commands

Run from the worktree root:

```sh
py() { nice -n 10 uv run -q --no-project --with numpy==2.3.5 python -I -B scripts/t1095_run.py "$@"; }
py prep    # t677_prep.py  -> results/t1095/replay/paras.json
py gate    # t677_gate.py  -> gate.json, gate.md
py score   # t677_score.py -> scores.json, scores.md, tables.md
```

`scripts/t1095_run.py` imports the committed T677 scripts unchanged. It sets the output folder
to `results/t1095/replay`, replaces the 6-process pool with an in-process serial call, and passes
`REPO=~/Source/voynich-research` (816e49d8), `BIBLES=~/Source/voynich-log/dl/bible`,
`DL=~/Source/voynich-log/dl`. Seeds are the scripts' own. numpy 2.3.5 as logged.
No solver is called.

As in the original, the replayed gate is committed before the score step. The score script also
stops unless its `gate.json` equals the committed `results/t677/gate.json`.

## Scope and time

Full replay, no subset. One gate (Latin Bible, output discarded) took 21 s; 21 gates, prep and
scores should take 10 to 20 minutes. Time cap per step: 1 hour.

## Comparison

Byte comparison of the six output files with `results/t677/`, then the numbers in `report.md`
and F767 against the replayed files. Files over 100 kB are not committed; their hashes go in
`replay/texts.sha256`.
