**supported.** T580's scripts, rerun unchanged with their own seeds on the current data, give back every logged number
in `results/t580/t580.md` and every replayable number in row F650. The full replay ran; no subset.

## Commands

From the worktree root (origin/main plus the `t983` scripts):

| Command | Exit |
|---|---:|
| `PYTHONHASHSEED=0 nice -n 10 python3 -P -s -B scripts/t983_time.py <scratch>` | 0 |
| `sh scripts/t983_replay.sh`, stage `controls` | 0 |
| same, stage `grid` | 0 |
| same, stage `verdict` | 0 |
| same, `scripts/t580_report.py` | 0 |
| `nice -n 10 python3 -P -s -B scripts/t983_compare.py` | 0 |

The replay took 7 min 52 s of wall time on a loaded machine, with the pool held to one worker by `scripts/t983_run.py`.
No old script was changed or patched. Inputs: `~/Source/voynich-research`, `~/Source/voynich-log/dl`, the logged `results/t572`,
`t579` and `t547`, and branch `origin/agent/t579-tables-lift-cap`. Python 3.14.5.

## Files

| Logged file | Replayed | Match |
|---|---|---|
| 10 verdict texts (20 files, main) | 20 of 20 byte-identical | yes |
| 18 fit-grid texts (36 files, a76fcb1) | 36 of 36 byte-identical | yes |
| `controls.json`, 41 values | byte-identical | yes |
| `controls.md` | byte-identical | yes |
| `grid.json`, 709 values | byte-identical | yes |
| `verdict.json`, 413 values | byte-identical | yes |
| `t580.json`, 234 values | byte-identical | yes |
| `t580.md`, 579 numbers above Reading (`numbers.csv`) | byte-identical | yes |
| `t580.svg` | byte-identical | yes |
| `run.log`, 42 lines | same lines apart from finishing order and progress counters | yes |

The replayed copies are in `replay/`. The texts are not committed; `texts.sha256` lists their hashes.

## Row F650 and the Reading section

The Reading section of `t580.md` is hand-written and the replay copies it from `reading.md`, so its file match proves
nothing. Its numbers are in this table, computed from the replayed json.

| Number | Logged | Replayed | Match |
|---|---|---|---|
| chosen cell x, p_h | x .25, p_h .05 | x .25, p_h .05 | yes |
| verdict word | undecided | undecided | yes |
| B edge excess / Voynich B | +.236 / +.250 | +.236 / +.250 | yes |
| B R in band | 5/5 | 5/5 | yes |
| B types / Voynich B | 2,357 / 2,307 | 2,357 / 2,307 | yes |
| B length CV / Voynich B | .360 / .354 | .360 / .354 | yes |
| B split share / Voynich B | 48.6% / 41.2% | 48.6% / 41.2% | yes |
| B one-off words / Voynich B | 55.7% / 67.9% | 55.7% / 67.9% | yes |
| verdict texts missing halves | 10 of 10 | 10 of 10 | yes |
| A edge excess / Voynich A | +.192 / +.138 | +.192 / +.138 | yes |
| A edge, R in band | 0/5, 0/5 | 0/5, 0/5 | yes |
| A types low by | 19% | 19% | yes |
| B fit one-off at x 0, .1, .25, .5, 1 (ends from logged T579) | 47, 50, 55, 61, 67% | 47, 50, 55, 61, 67% | yes |
| B written words with 1/2/3 half-units | 6.9/90.4/2.8% | 6.9/90.4/2.8% | yes |
| verdict median misses B, A | 2, 5 | 2, 5 | yes |
| x .5 p_h .05 off: types, singletons, edge, split | 9.7%, 10.1%, 6.7%, 21.5% | 9.7%, 10.1%, 6.7%, 21.5% | yes |
| x .5 p_h .05 eligible | no | no | yes |
| control texts byte-identical to T579 (x 0: 1, x 1: 2) | 3 of 3 | 3 of 3 | yes |
| lowest reader share, to one decimal (>=) | 99.1% | 99.1% | yes |
| B seed 900 misses | wordmi, halves | wordmi, halves | yes |

## Read against the text

- No number disagrees.
- F650's "halves misses on every text" holds for the ten verdict texts. It does not hold for the fit texts: at the
  chosen cell, seed 480 misses only `wordmi`. The Reading section says "all ten verdict texts", which is exact.
- The x 0 and x 1 ends of the one-off series (47%, 67%), and the Reading section's cap 2 figures (edge in band 0/5 on
  B, edge +.141 on A, split share 38.2% on B), come from T579's logged results. They match those files but T579 was not
  replayed here.
- F650's caveats about T572, T578 and T815 are about other tasks and were not checked.
