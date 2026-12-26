# T1831: the decode window over the manuscript

**Verdict under the plan's rule: undecided.** No letter model and key has power, because no noisy-cut control reads .80
of its letters. No manuscript cell passes the screen, so none reached the reserved folios.

**The verdict turns on one choice the plan made.** With the clean controls alone deciding power (reading R1), 108 of 120
cells have power, none passes, and the verdict is **refuted**. The owner of the rule should say which was meant.

Under either reading, no cell's lexicon share exceeds the best decoy of its letter model by more than .017. The screen
asks for .15.

Plan: [plan.md](plan.md). Rule: [t1821_forecast.md](../t1821_forecast.md), unchanged.

![Lexicon share of every run by letter model](share.svg)

## Rule 1: power

A control passes at .80 of its letters right. Each letter model has 4 clean and 4 noisy controls (2 keys x 2 parts).

| Letter model | Clean passing | Clean, lowest to highest | Noisy passing | Noisy, lowest to highest | Power (plan) | Power (R1) |
|---|---:|---|---:|---|---|---|
| latin | 4 of 4 | .890 to .904 | 0 of 4 | .713 to .721 | no | yes |
| herbal | 4 of 4 | .870 to .896 | 0 of 4 | .697 to .705 | no | yes |
| italian | 4 of 4 | .875 to .905 | 0 of 4 | .706 to .732 | no | yes |
| german | 4 of 4 | .898 to .917 | 0 of 4 | .627 to .721 | no | yes |
| czech | 4 of 4 | .872 to .898 | 0 of 4 | .685 to .734 | no | yes |
| french | 4 of 4 | .893 to .903 | 0 of 4 | .698 to .721 | no | yes |
| spanish | 4 of 4 | .887 to .898 | 0 of 4 | .705 to .723 | no | yes |
| greek | 4 of 4 | .879 to .900 | 0 of 4 | .694 to .715 | no | yes |
| hebrew | 2 of 4 | .148 to .849 | 0 of 4 | .094 to .706 | no | no |
| coptic | 4 of 4 | .885 to .901 | 0 of 4 | .361 to .711 | no | yes |

38 of 80 controls pass, so the run is not control-failed. Values per pair are in [power.csv](power.csv).

## Rule 2: screen

Best value over each letter model's 12 cells. A cell must meet all three clauses at once.

| Letter model | Manuscript share | Best decoy share | S1: margin (bar +.15) | S2: of control (bar .5) | S3: joint margin (bar -.191) |
|---|---:|---:|---:|---:|---:|
| latin | .308 | .304 | +.004 | .450 | -.453 |
| herbal | .361 | .358 | +.004 | .558 | -.511 |
| italian | .391 | .385 | +.006 | .517 | -.375 |
| german | .300 | .300 | -.000 | .396 | -.368 |
| czech | .457 | .476 | -.019 | .621 | -.552 |
| french | .388 | .371 | +.017 | .492 | -.495 |
| spanish | .349 | .350 | -.002 | .485 | -.298 |
| greek | .290 | .306 | -.016 | .420 | -.361 |
| hebrew | .646 | .640 | +.006 | 1.036 | -.539 |
| coptic | .274 | .278 | -.004 | .451 | -.516 |

| Clause | Cells passing, of all 120 | Of R1's 108 with power |
|---|---:|---:|
| S1 | 0 | 0 |
| S2 | 32 | 20 |
| S3 | 0 | 0 |

## Rule 3: confirmation

No cell went on under any reading, so [confirm.csv](confirm.csv) holds only its header. The reserved-text loader was
still checked (P5).

## Readings

| Reading | Change | Cells with power | Cells passing | Confirmed | Verdict |
|---|---|---:|---:|---:|---|
| **plan** | none | 0 | 0 | 0 | **undecided** |
| R1 | power from the clean controls alone | 108 | 0 | 0 | refuted |
| R2 | S1 and C2 against the cell's own 2 decoys | 0 | 0 | 0 | undecided |
| R3 | S2 against the noisy control | 0 | 0 | 0 | undecided |

Against a cell's own 2 decoys the largest S1 margin over all 120 cells is +.039, still under .15.

## What the plan got wrong

**It required the noisy controls for power.** A noisy control moves word cuts, and none of the 40 reads above .734. The
forecast already showed T1810's noisy copy at .733, so under this choice "refuted" was out of reach before any run. The
plan stays as committed, and R1 above is the other reading.

## Disagreements with the text

* **Sensitivity.** Issue #1439 says a failing window closes framings "for readings of about three quarters of letters or
  better". The forecast it fixes says the window catches "about 85 to 90% of letters or better". Nothing here supports
  three quarters.
* **The joint clause.** The forecast says it cannot reject a decoy. On the window it rejects all 120 cells: the generated
  (`timm`) decoy reaches a higher joint per unit than the manuscript in every cell, by .30 to 1.15. It decides nothing,
  as S1 already rejects every cell.
* **Hebrew.** The highest Hebrew decoy puts the S1 bar at .790, above the share of every clean Hebrew control (.608 to
  .783). No Hebrew cell could have passed. The part B clean controls read .148 and the part A noisy ones .094, so the
  solver also failed outright on some Hebrew runs.

## Checks

| Id | Check | Passed |
|---|---|---:|
| P1 | problem files match their hashes | 480 of 480 |
| P2 | recomputed joint per unit, share and accuracy equal the sprite's | 440 of 440 |
| P3 | rebuilt units, word types and words equal the problem file's | 440 of 440 |
| P4 | the reader returns the report's letters on the fit words | 440 of 440 |
| P5 | reserved and fit text loaders match `reserved.csv` and `.lines.json` | 102 of 102 |
| N1 | letters rotated one place read under .2 (highest .081) | 80 of 80 |
| N2 | the reader refuses a key one short | 10 of 10 |
| N3 | shuffled letters lose more than .05 share (least .294) | 38 of 38 |

For information: 0 of 240 decoys beats the other 23 of its letter model by .15.

## Commands

Run from the repo root at `nice -n 10`, Python 3.14, on a MacBook Air M5. `DL` is `~/Source/voynich-log/dl`.

| Command | Exit |
|---|---:|
| `shasum -a 256 -c --quiet results/t1820/problems.sha256` (in `DL/t1820_window/problems`) | 0 |
| `bash scripts/t1831_wait.sh` | 0 |
| `sh scripts/t1831_collect.sh`, with `SPRITE_RSH` set to the sprite rsync shell | 0 |
| `python3.14 -B -s scripts/t1831_score.py controls --dl DL --out results/t1831` | 0 |
| `python3.14 -B -s scripts/t1831_score.py manuscript --dl DL --out results/t1831` | 0 |
| `python3.14 -B -s scripts/t1831_score.py confirm --dl DL --out results/t1831` | 0 |
| `bash scripts/t1831_repeat.sh controls` | 0 |
| `bash scripts/t1831_repeat.sh manuscript` | 0 |
| `bash scripts/t1831_repeat.sh confirm` | 0 |
| `python3.14 -B -s scripts/t1831_graph.py` | 0 |

Each repeat scores its phase 6 times, plain and with `PYTHONHASHSEED` 0 to 4. All 18 reruns are byte-identical to the
committed files.

The controls phase takes 177 s and peaks at 2.2 GB per process.

## Runs

The 440 runs ran on voynich-sprite1 to 4 from 2026-12-25 22:30 to 2026-12-26 08:26, with no keeper giving up. The 880
`.json` and `.report` files are in `DL/t1828_runs/`, outside git. Their hashes are in [runs.sha256](runs.sha256).

## Order

| Step | Commit |
|---|---|
| plan | 36fce9f4 |
| scripts | aabdb234 |
| controls and decoys, rule 1 | e2f8812b |
| manuscript, rule 2 | 4095f37d |
| confirmation | 13234928 |
