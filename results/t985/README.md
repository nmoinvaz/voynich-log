# T985: replay of T546

**supported.** T546's committed scripts, rerun unchanged on the current data, reproduce every number in
`results/t546/t546.md` and in finding F620. All 2,904 values in `t546.json` are equal.

Full replay, no subset: the controls, 24 fit-grid and 20 verdict texts, both arms, on origin/main at
05533742 with the research checkout at 816e49d8. Plan: plan.md. The run took 1,131 s on one worker.

## Commands

From the worktree root. `R=~/Source/voynich-research`, `DL=~/Source/voynich-log/dl`,
`OUT=$PWD/results/t985/replay/t546`, `WORK` a scratch folder. `results/t985/replay/t544` is an uncommitted symlink
to `../../t544`.

| Command | Exit |
|---|---:|
| `PYTHONHASHSEED=0 OMP_NUM_THREADS=1 gtimeout 10800 nice -n 10 uv run -q --no-project python -P -s -B scripts/t971_run.py scripts/t546_final_pen_lift.py $R $DL/bible $WORK $DL $OUT $DL > $OUT/t546.log 2>&1` | 0 |
| `nice -n 10 uv run -q --no-project python -P -s -B scripts/t546_report.py $R $DL/bible $WORK $DL $OUT > $OUT/report_stdout.txt` | 0 |
| `nice -n 10 uv run -q --no-project python -I -B scripts/t985_compare.py` | 0 |

No patched copies and no extra packages. `scripts/t971_run.py` runs the old script with its two-worker pool held to
one worker, so log lines and the keys of `t546.json` come in another order.

## Compared

| File | Result |
|---|---|
| t546.json values | 2,904 logged, 2,904 replayed, 0 differ |
| t546.json | DIFFERS |
| t546.md | byte-identical |
| controls.md | byte-identical |
| t546.svg | byte-identical |
| verdict texts (lines and layout) | 40 of 40 byte-identical |
| fit-grid texts against 1b8a1d8 | 48 of 48 byte-identical; 48 replayed |
| run.log | 168 and 168 lines; same lines when sorted: True |

| Number (F620 and t546.md) | Logged | Replayed | Match |
|---|---|---|---|
| Verdict, half / cell | undecided / undecided | undecided / undecided | yes |
| Chosen p_f, p_o, half; cell | [0.95, 0.1]; [0.85, 0.3] | [0.95, 0.1]; [0.85, 0.3] | yes |
| Half split share B / A | 37.5% / 29.8% | 37.5% / 29.8% | yes |
| Half singletons B / A | 72.4% / 72.1% | 72.4% / 72.1% | yes |
| Half types per 10k B / A | 2,640 / 2,722 | 2,640 / 2,722 | yes |
| Voynich types per 10k B / A | 2,307 / 2,966 | 2,307 / 2,966 | yes |
| T544 types per 10k B / A | 3,585 / 3,682 | 3,585 / 3,682 | yes |
| Half median misses B / A | 4 / 5 | 4 / 5 | yes |
| Half edge B / A | 0.319 / 0.238 | 0.319 / 0.238 | yes |
| Voynich edge B / A | 0.250 / 0.138 | 0.250 / 0.138 | yes |
| Half R in band B / A | 1/5 / 0/5 | 1/5 / 0/5 | yes |
| Half CV B / A | 0.496 / 0.510 | 0.496 / 0.510 | yes |
| Voynich CV B / A | 0.354 / 0.390 | 0.354 / 0.390 | yes |
| T544 CV B / A | 0.514 / 0.519 | 0.514 / 0.519 | yes |
| Half T529 ratio B / A | 0.46 / 0.42 | 0.46 / 0.42 | yes |
| Half word-pair MI B / A | 0.183 / 0.149 | 0.183 / 0.149 | yes |
| Voynich word-pair MI B / A | 0.082 / 0.060 | 0.082 / 0.060 | yes |
| Texts of 10 over 1.5 x Voynich word-pair MI, half | 10 | 10 | yes |
| Half near-repeat in band B / A | 0/5 / 5/5 | 0/5 / 5/5 | yes |
| Half types in band B / A | 5/5 / 5/5 | 5/5 / 5/5 | yes |
| Cell split share B / A | 22.7% / 16.0% | 22.7% / 16.0% | yes |
| Cell median misses B / A | 2 / 5 | 2 / 5 | yes |
| Cell table entries ending in a final glyph B / A | 91.0% / 90.8% | 91.0% / 90.8% | yes |
| Half prefix halves ending in a final glyph B / A | 18.6% / 18.2% | 18.6% / 18.2% | yes |
| Lowest reader, half | 99.02% | 99.02% | yes |
| Lowest reader, all 20 | 99.02% | 99.02% | yes |
| B seed 680 half, misses | R, wordmi, near, CV | R, wordmi, near, CV | yes |
| T539 control identical | [True, True] | [True, True] | yes |
| T544 control identical B; A | [True, True]; [True, True] | [True, True]; [True, True] | yes |

## Disagreements with the text

None found. The Reading section of `t546.md` is fixed text in the report script, so its byte match proves nothing
about it. Its numbers were checked by hand against the replayed tables and `t546.json`, and they agree.

## Not covered

- T544's values are read from `results/t544/t544.json`. Only its seed 660 texts were remade (controls, byte-identical).
- F620's "rescored here" check on seed 680 was not repeated as a separate scoring of the saved text. The replayed text
  is byte-identical and misses the same four traits.
- The 99% reader bar and the T518 classifier controls were rerun only as part of the script.
