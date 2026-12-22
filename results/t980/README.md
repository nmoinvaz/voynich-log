# T980: replay of T544

**supported.** T544's committed scripts, rerun unchanged on the current data, reproduce every decisive number
of `results/t544/t544.md` and finding F616, and every output file exactly. T544's own verdict stays undecided.

Full replay, no subset: 22 scored texts and the control. origin/main at 7226a2f8, research checkout at 816e49d8,
Python 3.14.7. 706 s for the run and report on a loaded machine. Plan: plan.md.

## One disagreement, in the logged text only

F616 and the Reading section of t544.md (`results/t544/t544.md:102`, also hardcoded in
`scripts/t544_report.py`) give word-length CV in B as .52. The five verdict seeds in the same report's trait
table (`results/t544/t544.md:53`) have median .514, so .51. The replay gives the same five values. .52 is the
median of the fit seeds 480-482 (.521) and of section A's verdict seeds (.519). The CV is not one of the five
verdict checks, and the conclusion (too wide against .35) does not change.

F616's "first to bring split share and singletons into range" was already corrected by F617 and was not retested.

## Compared

| File or set | Logged | Replayed | Match |
|---|---|---|---|
| t544.json values | 1,432 | 1,432, 0 differ | yes |
| t544.md, t544.svg, controls.md | committed | byte-identical | yes |
| run.log lines, order aside | 97 | 97 | yes |
| verdict texts and layouts | 20 files | 20 identical | yes |
| grid texts and layouts (commit 92114a7) | 24 files | 24 identical | yes |

| Number (F616 unless noted) | Logged | Replayed | Match |
|---|---|---|---|
| verdict | undecided | undecided | yes |
| fit cell p_w / p_h | .85 / .1 | .85 / .1 | yes |
| split share B / A | 42.5 / 31.0% | 42.5 / 31.0% | yes |
| Voynich split share B / A | 41.2 / 33.2% | 41.2 / 33.2% | yes |
| singletons B / A | 72.5 / 74.0% | 72.5 / 74.0% | yes |
| Voynich singletons B / A | 67.9 / 68.8% | 67.9 / 68.8% | yes |
| types per 10k B / A | 3,585 / 3,682 | 3,585 / 3,682 | yes |
| Voynich types per 10k B / A | 2,307 / 2,966 | 2,307 / 2,966 | yes |
| word-length CV B (Voynich) | .52 (.35) | 0.514 (0.354) | no (see below) |
| median misses B / A | 4 / 4 | 4 / 4 | yes |
| T529 ratio B / A | .71 / .71 | 0.71 / 0.71 | yes |
| Voynich T529 ratio A / B | .95 / 1.09 | 0.95 / 1.09 | yes |
| regular-join share B / A | 5.0 / 5.5% | 5.0 / 5.5% | yes |
| Voynich regular-join share B / A | 6.8 / 8.2% | 6.8 / 8.2% | yes |
| lowest reader, verdict texts | 99.13% | 99.13% | yes |
| edge excess B / A | .344 / .244 | 0.344 / 0.244 | yes |
| Voynich edge excess B / A | .250 / .138 | 0.250 / 0.138 | yes |
| h2 chars B / A | 2.343 / 2.302 | 2.343 / 2.302 | yes |
| Voynich h2 chars B / A | 1.996 / 2.143 | 1.996 / 2.143 | yes |
| p_w 1, p_h 0 = T539 B seed 630 (lines, layout) | identical | identical | yes |
| reader on the control text | 99.70% | 99.70% | yes |
| written words with 4+ half-units (notes) | 4.6% | 4.6% / 4.6% | yes |
| T539 split share B / A (t544.md) | 10.3 / 5.9% | 10.3 / 5.9% | yes |
| T539 singletons B / A (t544.md) | 51.6 / 58.4% | 51.6 / 58.4% | yes |
| T539 median misses B / A (t544.md) | 1 / 3 | 1 / 3 | yes |

## Commands

From the worktree root. `R=~/Source/voynich-research`, `DL=~/Source/voynich-log/dl`, `WORK` a scratch folder,
`OUT=$PWD/results/t980/replay/t544`. `results/t980/replay/t535` and `t539` were temporary symlinks to
`../../t535` and `../../t539`, which the report script reads.

| Command | Exit |
|---|---:|
| `PYTHONHASHSEED=0 OMP_NUM_THREADS=1 gtimeout 2700 nice -n 10 uv run -q --no-project python -P -s -B scripts/t980_run.py scripts/t544_unit_spaces.py $R $DL/bible $WORK $DL $OUT $DL > $OUT/run.log 2>&1` | 0 |
| `nice -n 10 uv run -q --no-project python -P -s -B scripts/t544_report.py $R $DL/bible $WORK $DL $OUT` | 0 |
| `nice -n 10 uv run -q --no-project python -I -B scripts/t980_compare.py > results/t980/compare.txt` | 0 |

`scripts/t980_run.py` (a copy of `t969_run.py`) holds the script's two-worker pool to one worker. No old script
was changed or patched. No extra packages. The replayed texts are not committed because they equal the
originals byte for byte.
