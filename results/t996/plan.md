# T996 plan: replay T409

Written before any replay run.

## Command

Run from the worktree root. The script is unchanged. Its own seed (409) and draw count (2000) apply.
Arguments follow its usage line `REPO BIBLES WORK DL OUT.md`.

```sh
V=~/Source/voynich-log
nice -n 10 gtimeout 600 uv run -q --no-project --with numpy python -I -B scripts/t409_label_closers.py \
  ~/Source/voynich-research $V/dl/bible /private/tmp/claude-501/t996 $V/dl results/t996/replay/t409.md \
  > results/t996/replay/run.log 2> results/t996/replay/err.log
echo "exit $?" >> results/t996/replay/run.log
```

numpy is supplied because the script's import chain (anomaly_map, vx) pulls in older modules.
Those modules read the arguments at import time, so all four path arguments are given.

## Time

Importing the script and loading both transcriptions took 0.29 s. The full run should take seconds.
The whole task is replayed, with no subset.

## Comparison

- Byte comparison of t409.md, run.log and err.log with results/t409/.
- Every number in results/t409/t409.md and in row F433 of findings.csv.
- Numbers that F433's notes cite from T840 and T904 belong to those tasks and are out of scope.

## Verdict rule

As filed in issue #599. Supported if every decisive number reproduces exactly. Refuted if one differs.
Undecided if the script cannot run.

## Data

voynich_20261028/data in the research checkout, revision 816e49d8.

| File | SHA-256 |
|---|---|
| ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |
