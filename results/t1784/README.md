# T1784: corrected word-level decode of the merged text (#1390)

**Verdict: control-failed.** No language passed the planted control, so the manuscript was not solved. There are no family-to-word assignments to report.

Plan: [plan.md](plan.md), pushed before any value. Full tables: [gate.md](gate.md), [tune.md](tune.md).

## Gate

Bars, all to hold in all 3 seeds: recovery at least .40, at least .05 above the rank key, and the planted text's H above every no-plaintext text's H.

| language | recovery, seeds 1 / 2 / 3 | above the rank key | planted H | highest no-plaintext H | seeds passing |
|---|---|---|---|---:|---:|
| Latin | .318 / .328 / .331 | +.058 to +.070 | 1.90 to 1.95 | 0.68 | 0 of 3 |
| Italian | .393 / .377 / .438 | +.249 to +.309 | 2.64 to 2.85 | 1.35 | 1 of 3 |
| German | .483 / .472 / .307 | +.194 to +.377 | 1.88 to 1.94 | 0.79 | 2 of 3 |

The rank-key bar and the H bar held in all 9 runs. Only recovery failed.

## The score now works

In T1777 a planted text could not be told from text with no plaintext. Here the planted text's H beat Timm, Naibbe and all 5 line shuffles in 9 of 9 runs, each by more than the spread over restarts.

## Why recovery failed (added after the gate, not deciding)

![Gate recovery by restart](t1784_gate.svg)

* A key could have read .96 to .98 of the scorable tokens ([diag.md](diag.md)). The bar was within reach of the alphabet.
* The search does not settle. Over the 72 restarts recovery runs from .14 to .48, and in 7 of 9 texts the restart with the best objective is not the one that reads best.
* The chosen setting is at the grid's edge in moves and temperature. A longer or hotter search was not tried.
* On the development texts the solved key outscored the same key with every known family reset to its true word, in all three languages. The other families kept their solved values, which favors the solved key, so this does not show that the objective peaks away from the truth.

| language | objective, solved | objective, known families reset to truth |
|---|---:|---:|
| Latin | -17,480 | -20,158 |
| Italian | -18,687 | -20,347 |
| German | -23,388 | -24,734 |

## What the plan did not foresee

* The grid was too narrow: the winner sits at its corner.
* Development recovery overstated the gate. German read .72 on the development text and .31 to .48 on the gate texts.
* Timm and Naibbe have about 90% of tokens keyed and the planted texts 59% to 71%. H is a per-pair mean, but the controls are not matched in vocabulary size.

## Departures and choices

* The issue's runner paragraph says to attempt no decoding, while its rule and the assignment say this is a decode attempt. The line was taken as boilerplate. No manuscript text was solved in the end.
* T1777's stems arm is not in this issue's rule and was left out.
* The solver starts from the rank key with its source unchanged: families go in as 150 pair groups with a start table and pair-move rate 0. Each solve first runs with 0 moves and must return the rank key.

## Commands

Python 3.14 standard library, `solver/` at 73d38a1c, at most 2 solver processes at nice 10. Each step ran twice, `PYTHONHASHSEED` 0 and 1.

| command | exit codes | outputs byte-identical |
|---|---|---|
| `sh scripts/t1784_twice.sh tune` | 0, 0 | yes |
| `sh scripts/t1784_twice.sh gate` | 0, 0 | yes |
| `sh scripts/t1784_twice.sh diag` | 0, 0 | yes |
| `python3.14 -B -s scripts/t1784_graph.py` | 0 | not compared |
| `scripts/t1784_score.py` | not run | |

Before the plan was pushed, the start-key self-test failed once on synthetic data too sparse for the start table. The start step and the test data were changed. The first run of the ceiling check exited 1 because it wrote no JSON.
