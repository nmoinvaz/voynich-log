# T1807: blind solves of the tune cipher under the length-fair objectives

Issue #1415. A build task: no verdict. The forecast is [`../t1807_forecast.md`](../t1807_forecast.md), the plan
[`plan.md`](plan.md). Only the tune cipher (T580 B seed 900) was read; no held-out cipher and no Voynich text.

## Result

`llr` and `chan` searches read .85 to .88 of the letters blind, at all 3 seeds. `current` reads .10 to .11.
The forecast is that the .30 gate passes under `llr` and `chan` on this cipher and fails under `current`.

![Letter accuracy per solve](t1807.svg)

## Deciding values against their bars

| check | value | bar | result |
|---|---|---|---|
| inputs under `PYTHONHASHSEED` 0-4 | 1 distinct set | 1 | pass |
| P0: `terms` on 4 committed states, largest relative difference | 0.0 | <= 1e-6 | pass |
| P1: blind `current` 0 against the committed found state | same key, same splits | same | pass |
| P1b: the same solve against T844's cell | accuracy .1118 and split match .6835 equal, objective difference 0.0 | equal, <= 1e-9 | pass |
| P2: true splits, `current`, seed 0 | .990 | >= .90 | pass |
| negative control, 9 permuted keys: largest null mean | .053 | < .15 | pass |
| gate, `current` median | .106 | >= .30 | fails |
| gate, `llr` median | .852 | >= .30 | passes |
| gate, `chan` median | .854 | >= .30 | passes |
| `llr` median gain over `current` | +.747 | separable above .006 | separated |
| `chan` median gain over `current` | +.748 | separable above .009 | separated |

Reported, not gating: true splits read .991 under `llr` and under `chan`. `current` seeds 1 and 2 give T844's
accuracy and split match exactly (.106, .102), so all three `current` seeds reproduce F1881's cells.

## What it shows, and what it does not

- Under `llr` and `chan` each found state ranks 8,900 to 10,600 nats above the truth-pinned one and is more
  accurate (.85 to .88 against .81 to .84; split match .91 to .93 against .87 to .90). The committed pinned states
  chose their splits under `current`, so their `llr` and `chan` values are a floor, as the plan said.
- One cipher of our own design. Its plaintext is Latin Bible text and the letter model is trained on Latin
  Bible text, which favors the search.
- The training text holds little of the plaintext itself: 0.5% of the plaintext's 30-letter runs occur in it
  (`check.json`, added after the results, decides nothing).
- The 3 seeds vary the starting segmentation and the search, not the cipher.
- Nothing here is evidence about a held-out cipher or the manuscript.

## Where the plan was wrong

Nothing found. No bar changed.

## Commands

From the worktree root. `solver_obj` was built with `CARGO_BUILD_JOBS=4 nice -n 10 cargo build --release`
(exit 0); the binary's hash is in `binary.sha256`.

| command | log | exit |
|---|---|---:|
| `bash scripts/t1807_control.sh` | `control.log` | 0 |
| `bash scripts/t1807_score.sh` | `score.log` | 0 |
| `. scripts/t1807_env.sh; python3.14 -B -s scripts/t1807_check.py <REPO> <BIBLES> results/t1807 <DL> results/t1807` | `check.json` | 0 |
| `bash scripts/t1807_repeat.sh` | `repeat.log` | 0 |
| `bash scripts/t1807_compare.sh` | `compare.log` | 0 |

A blind solve took 2,700 to 3,220 CPU seconds, a true-split solve 4,280 to 4,550, on an Apple M5 Pro shared
with other work.

## Repeat

All 12 solves and the null ran a second time into `results/t1807/repeat/`, which is not committed. All 15 files
(12 states, each with its stdout hash, `control.json`, `committed.json`, `null.json`) are byte-identical, and the
report and graph regenerate byte-identical.
