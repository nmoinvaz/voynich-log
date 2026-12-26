# T1831 plan: score the decode window over the manuscript (issue #1439)

A new test, not a recount. The rule is [`results/t1821_forecast.md`](../t1821_forecast.md) as committed (F1910),
unchanged. Written and pushed before any value it judges. No run result had been opened when this was written; the only
values read were the sprites' finished-run counts, all 0. Steps the rule leaves open are chosen here and marked
"chosen".

## Units

| Unit | Source |
|---|---|
| Runs | the 440 rows of `results/t1820/jobs.csv`: 80 `control`, 120 `shuffle`, 120 `timm`, 120 `manuscript`. A decoy is a `shuffle` or `timm` run |
| Run output | `dl/t1828_runs/<run_id>.report` (the kept restart's solver report) and `.json` (the sprite's score), collected by `scripts/t1828_collect.sh` |
| Problems | `dl/t1820_window/problems/`, checked against `results/t1820/problems.sha256` |
| Cell | letter model x text x key x part: 120, one `manuscript` run each |
| Pair | letter model x key: 20 pairs, 6 cells each |
| Letter model = "language" (chosen) | the 10 models of `t1820_text.MODELS`. `herbal` is not pooled with `latin` |
| Lexicon share | `t1820_score.py`'s scorer for the run's letter model, loaded by `scripts/t1821_score.py` (`t1820()`, pinned at 01d60257) |
| Joint per unit | the report's joint over its letter count, as `t1820_window.scored` gives it |
| Letters read right | `t1806_score.score` against the control's `.truth.jsonl` (T587's count) |
| Reader | `scripts/t1821_apply.py`: `load_state` and `Run`. Fit words: the run's problem `.lines.json`, in order. Alphabet: the problem file's `A` section |
| Reserved text | the folios of `results/t1820/reserved.csv`: `t1820_text.manuscript(dl, part, every other folio)`, then the cell's text transform |

## Order

1. This plan is committed and pushed.
2. All 80 control runs and all 240 decoy runs are collected, scored and committed, with rule 1's result per pair. No
   manuscript run's `.json` or `.report` is opened or scored before that commit. Collecting copies and hashes them,
   which shows nothing of their content.
3. The 120 manuscript runs are scored under rule 2 and committed.
4. Rule 3's confirmation is run and committed.
5. `results/t1831/README.md`.

`scripts/t1831_score.py` enforces the order: its `manuscript` phase refuses to run unless phase 2's files are committed
and unchanged, and its `confirm` phase unless phase 3's are.

## Rule 1: power

* A control run **passes** when it reads at least .80 of its letters right.
* **A pair has power only when all four of its controls pass** (chosen): part A and part B, clean and noisy. The rule
  says "a letter model and key whose planted control reads under .80 letters blind is out", T1820's planted control is
  a cipher and its noisy copy, and the forecast says "rule 1 puts any control under 80% out". A failing control drops
  only its own pair.
* The scored part stops, verdict **control-failed**, only when every one of the 80 controls fails.

## Rule 2: screen, on the fit folios

A cell of a pair with power passes when its `manuscript` run meets all three. Each comparison is `>=`.

| Clause | Value | Bar | Compared against (chosen) |
|---|---|---|---|
| S1 | share minus the highest decoy share | .15 | all 24 decoys of the letter model (both kinds, 3 texts, 2 keys, 2 parts) |
| S2 | share over its control's share | .5 | the clean control of the same model, key and part |
| S3 | joint per unit minus the highest decoy joint per unit | -.191 | the cell's own 2 decoys (same model, text, key, part) |

S3 uses the cell's own decoys because joint per unit compares only runs of one letter model and key, and a text
transform raises it by itself (`results/t1820/README.md`, `plan.md`).

At most 5 passing cells go on: those with the largest S1 value, then the largest S3 value, then `run_id` (chosen).

## Rule 3: confirmation, on the reserved folios

For each cell that goes on:

* The reader takes the manuscript run's units and key, held fixed, and reads the cell's reserved text. The **held
  share** is the lexicon share of that reading.
* C1: held share `>=` .8 x the run's own fit share.
* C2: held share minus the highest **decoy held share** `>=` .15. Each of the letter model's 24 decoy runs reads the same
  reserved text with its own units and key (chosen: the same decoy set as S1).
* A cell is **confirmed** when C1 and C2 hold.

`t1821_apply.py` reads one letter per unit. For key `two` it reads each unit's first letter (`key`) and ignores the
second (`key2`), since the rule names that script and this task writes no new method code (chosen). The fit share stays
the run's own, so a `two` cell that uses second letters is held to a higher bar than its reader can reach. The number of
two-letter units is reported per cell.

## Verdict

| Verdict | Condition |
|---|---|
| control-failed | every planted control fails, or a check below fails |
| supported | at least one cell confirmed |
| refuted | no cell confirmed and at least 90 of the 120 cells (75%) have power |
| undecided | no cell confirmed and fewer than 90 cells have power |

The rule has no "mixed" outcome, so none is given.

**Abstain.** A missing run, a keeper that logs `gave up` or `time cap reached`, or an input that cannot be loaded gives
no verdict: the task stops and reports. A crash or a wrong value in the code is a bug: stop and report. A reading with
no word of 3 or more letters has share 0.

## Readings reported beside the deciding one

The choices above decide. These are computed too, one change at a time, with cells passing, cells confirmed and the
verdict each would give. None changes the verdict.

| Id | Change |
|---|---|
| R1 | a pair has power when both clean controls pass (noisy ignored) |
| R2 | S1 and C2 compare against the cell's own 2 decoys |
| R3 | S2 uses the noisy control of the same model, key and part |

## Positive controls

Rule 1's 80 planted controls are the positive controls of the test, reported before any manuscript run is scored.
These check the scoring code. Each must hold for every run it names.

| Id | Check | Runs | Pass bar |
|---|---|---|---|
| P1 | every problem file matches `results/t1820/problems.sha256` | 480 files | all |
| P2 | joint per unit, share and (controls) accuracy recomputed from the `.report` equal the sprite's `.json` | every run scored | exactly equal |
| P3 | the problem rebuilt by the reader from the fit words has the problem file's units, word types and words | every run scored | equal |
| P4 | the reader on the fit words returns the report's letters: all of them (`one`), every letter of a unit without `key2` (`two`) | every run scored | equal |
| P5 | the reserved loader gives `reserved.csv`'s word count for every folio and part, and the fit loader gives each manuscript problem's `.lines.json` | 20 folios, 60 problems | equal |

## Negative controls

| Id | Check | Runs | Pass bar |
|---|---|---|---|
| N1 | letters rotated one place in the alphabet, scored against the truth | 80 controls | under .2 right |
| N2 | the reader given a state with one key fewer | the first control run of each letter model | raises |
| N3 | lexicon share of the run's letters shuffled, `random.Random("1831-n3-<run_id>")` | every passing control | lower than the run's share by more than .05 |

For information, no bar: each decoy run put through S1 against the other 23 decoys of its letter model.

## Seeds and determinism

Scoring draws nothing at random except N3's seeded shuffle. No solver is run. Every phase is run twice from the
collected files, then under `PYTHONHASHSEED` 0 to 4, and the outputs compared byte for byte.

## Files

| File | Content |
|---|---|
| `scripts/t1831_collect.sh` | collects finished runs from the four sprites |
| `scripts/t1831_wait.sh` | waits until the keepers or a set of runs are done |
| `scripts/t1831_score.py` | phases `controls`, `manuscript`, `confirm` |
| `scripts/t1831_repeat.sh` | every phase again, compared |
| `scripts/t1831_graph.py` | `share.svg`: cell shares against their decoys' |
| `results/t1831/controls.csv`, `decoys.csv`, `power.csv`, `checks_controls.json` | phase 2 |
| `results/t1831/manuscript.csv`, `screen.json`, `checks_manuscript.json` | phase 3 |
| `results/t1831/confirm.csv`, `verdict.json`, `checks_confirm.json` | phase 4 |
| `results/t1831/README.md` | verdict, deciding values, commands, exit codes |

Outputs hold run ids and numbers only. Manuscript and Bible words stay under `dl/`. Python 3.14, standard library only,
at most 2 processes at `nice -n 10`.
