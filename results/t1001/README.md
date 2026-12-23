# T1001: replay of T541

**supported.** T541's committed scripts, rerun unchanged on the current data, reproduce every decisive number
of `results/t541/t541.md` and finding F613, and every output file exactly. T541's own verdict stays refuted.

Full replay, no subset: 28 texts scored plus the control. origin/main at 9b0e396a, research checkout at 816e49d8,
Python 3.14.7. About 13 minutes for the three commands on a loaded machine. Plan: plan.md.

## One disagreement, in the logged text only

F613 (`findings.csv:614`) gives the Voynich's B one-off split types as "854 irregular and 475 regular".
The irregular count is 855: `results/t529/t529.json` has `voynich.B.I = [1915, 855]`, and the replayed
`t541.json` gives 1915 types at 44.648% split. 475 matches. The likely cause is truncating 854.99999999.
The count is T529's, restated as background. It is not in `results/t541`, not one of T541's checks, and the
conclusion does not change.

## Compared

| File or set | Logged | Replayed | Match |
|---|---|---|---|
| t541.json values | 1,259 | 1,259, 0 differ | yes |
| controls.md, t541.svg | committed | byte-identical | yes |
| t541.md without its Exploratory section | committed | byte-identical | yes |
| Exploratory table (from t541_voynich_pairs.py) | 6 table lines | identical | yes |
| run.log lines, order aside | 112 | 112 | yes |
| verdict texts and layouts | 20 files | 20 identical | yes |
| grid texts and layouts (commit 282f0f6) | 36 files | 36 identical | yes |

| Number (F613) | Logged | Replayed | Match |
|---|---|---|---|
| verdict | refuted | refuted | yes |
| chosen f | .25 | .25 | yes |
| eligible cipher pairs B / A | about 1.2% | 1.15 / 1.19% | yes |
| Voynich regular-join share B / A | 6.8 / 8.2% | 6.8% / 8.2% | yes |
| split share B / A | 8.8 / 6.0% | 8.8 / 6.0% | yes |
| Voynich split share B / A | 41.2 / 33.2% | 41.2 / 33.2% | yes |
| singletons B / A | 51.7 / 58.6% | 51.7 / 58.6% | yes |
| median misses B / A | 1 / 3 | 1 / 3 | yes |
| T529 ratio B / A | .40 / .35 | .40 / .35 | yes |
| lowest reader, verdict texts | >= 99.29% | 99.29% | yes |
| B grid split at f .08/.15/.25 | 9.5 / 8.5 / 10.0% | 9.5 / 8.5 / 10.0% | yes |
| join test off = T535 B seed 610 (lines, layout) | identical | identical | yes |
| T518 controls | pass | pass | yes |
| Voynich T529 ratio A / B | .95 / 1.09 | .95 / 1.09 | yes |
| B seed 640 misses | [wordmi] | [wordmi] | yes |
| Voynich B split types, irregular / regular | 854 / 475 | 855 / 475 | no (see above) |

## Commands

From the worktree root. `R=~/Source/voynich-research`, `DL=~/Source/voynich-log/dl`, `WORK` a scratch folder,
`OUT=$PWD/results/t1001/replay/t541`. `results/t1001/replay/t539` was an uncommitted symlink to
`../../t539`, which the report script reads.

| Command | Exit |
|---|---:|
| `PYTHONHASHSEED=0 OMP_NUM_THREADS=1 gtimeout 7200 nice -n 10 uv run -q --no-project python -P -s -B scripts/t1001_run.py scripts/t541_regular_joins.py $R $DL/bible $WORK $DL $OUT $DL > $OUT/run.log 2>&1` | 0 |
| `nice -n 10 uv run -q --no-project python -P -s -B scripts/t541_report.py $R $DL/bible $WORK $DL $OUT` | 0 |
| `nice -n 10 uv run -q --no-project python -P -s -B scripts/t541_voynich_pairs.py $R $DL/bible $WORK $DL $OUT > results/t1001/pairs.txt` | 0 |
| `nice -n 10 uv run -q --no-project python -I -B scripts/t1001_compare.py \| tee results/t1001/compare.txt` | 0 |

`scripts/t1001_run.py` holds the script's two-worker pool to one worker. `scripts/t1001_time.py` is the timing
step behind the plan (exit 0). No old script was changed or patched. No extra packages. The replayed texts are
not committed because they equal the originals byte for byte.
