# T1821 part A: the fixed-key reader (issue #1429)

**Verdict under the plan's rule: supported.** A key fit on the tune cipher's first 80% of lines, with its units and key held
fixed, reads the last 20% at .904 letters right, against .903 on the fit part (ratio 1.001; bar .8). The reader reproduces
every fitted run's own reading byte for byte. Plan: `plan.md`. No manuscript text was touched.

## Deciding values

| Value | Result | Bar | Pass |
|---|---|---|---|
| P1 reader on fit text equals the state's letters (3 kept round-2 states) | byte equal, 3 of 3 | byte equal | yes |
| P2 rebuilt problem rescored by the binary equals the state's joint | equal to the last digit, 3 of 3 | relative 1e-9 | yes |
| P3 per-word reading rejoins the input glyph words | equal, 3 of 3 | equal | yes |
| N1 key rotated one letter, agreement with the state's letters | 0.0 for all 3 | < .2 | yes |
| N2 state of the wrong size given to the reader | raises `ValueError` | raises | yes |
| N3 held-out read with the key's letters shuffled among units | .0255 | < .2 | yes |
| Fit letters of every fit seed equal that seed's state letters | 3 of 3 | equal | yes |
| Fit part `acc_all`, kept state (seed 2, restart 2, joint -128,994.9) | .9031 | >= .80 | yes |
| Held-out `acc_all`, kept state | .9041 | >= .8 x fit = .7225 | yes |
| Held-out / fit, kept state; seeds 1, 2, 3 | 1.0011; 1.0003, 1.0011, 1.0021 | all >= .8 | yes |

The verdict is supported. Seeds, restarts and the exact split: 36 restarts (12 per seed), 2,115 fit lines holding 18,408 words
(80.04%), 4,592 held-out words. Graph: `results/t1821/transfer.svg`.

![transfer](../t1821/transfer.svg)

## Read these with the headline

| Held-out tokens | Share | Letters right |
|---|---:|---:|
| Word type seen in the fit | .900 (4,131) | .956 |
| Word type not seen | .100 (461) | .586 (.585 to .588 over the 3 seeds) |
| All | 1.0 (4,592) | .904 |
| Blank (no usable split) | 97 words | counted wrong |

The held-out part matches the fit part because nine tenths of its words are types the fit saw. The 461 unseen tokens read
at .586, through the reader's split rule (highest summed log unit count among usable splits). `acc_all` counts a letter
only where the word's split is the true split, so it is T587's metric, not a raw character match. The fit and held-out
parts are both the same cipher and the same planted language, so this shows transfer within one text, not across texts.

## Files

| File | Holds |
|---|---|
| `scripts/t1821_apply.py` | the reader: `Run` rebuilds a run's units from its fit words and state; CLI reads a text file and can `--verify` against the state |
| `scripts/t1821_transfer.py`, `.sh`, `_repeat.sh`, `_graph.py` | controls, the 80% fit, scoring, repeat, graph |
| `results/t1821/apply/control.json` | P1 to P3, N1, N2 per state |
| `results/t1821/apply/fit.jsonl`, `states/` | every restart's row, each seed's best state, the kept state |
| `results/t1821/apply/units.json` | the kept run's units, letters, fit counts and fit splits |
| `results/t1821/apply/heldout_letters.txt` | the held-out reading |
| `results/t1821/transfer.json` | every value above, per seed |

## Commands and exit codes

All from the worktree root, under `nice -n 10`, 2 binary processes at a time. `WORK` holds the binary, built with
`CARGO_TARGET_DIR` set outside the repo.

| Command | Exit |
|---|---|
| `scripts/t1821_transfer.sh build` (equivalent `cargo build --release`) | 0 |
| `scripts/t1821_transfer.sh control results/t1821` | 0 |
| `scripts/t1821_transfer.sh fit results/t1821` | 0 |
| `scripts/t1821_transfer.sh score results/t1821` | 0 |
| `scripts/t1821_transfer_repeat.sh <scratch>` | 0 |
| `scripts/t1821_apply.py --verify` on the tune text and the seed 5 state | 0 (`verify: true`) |
| `scripts/t1821_transfer_graph.py` | 0 |

Repeat: control, fit and score were run again into a scratch folder and 9 files compared with `cmp`: all byte-identical. Score
was then run again under `PYTHONHASHSEED` 1, 2, 3 and 4 (the kept run used 0): `transfer.json` and `units.json` identical in
all four, so the spread over seeds 0 to 4 is zero.

## What the plan got wrong or left open

* **The held-out bar is the plan's own.** The issue sets no bar for part A; the plan borrowed rule (3)'s .8 ratio. The reading
  above holds under any bar up to a ratio of 1.0.
* **"At least 12 restarts each"** was read as per seed (36 in all). A run with 12 restarts in all was not made. The three
  seeds' best states, each from 12 restarts, have held-out/fit ratios of 1.0003, 1.0011 and 1.0021, and their joints
  differ by 20 nats (-129,014.7 to -128,994.9).
* **A script bug, fixed before the committed run.** The first `score` run overwrote a held-out field named `tokens_seen`
  (a share) with a count; the field is now `share_seen`. No value that decides anything changed.
* **P1 is close to a tautology for a seen word type**, which keeps its fit split. The unseen-word rule alone agrees with the fit
  split on .894, .919 and .985 of word types (`rule_alone_matches_fit_split` in `control.json`); that figure decides nothing.
* **Output paths.** The task allows `results/t1821/apply/` and `transfer.json`; the runner template asks for plan and README
  in `results/t1821/apply/`. Both are used.
