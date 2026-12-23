# T1074: replay of T526

**Supported.** T526 reproduces exactly. All eight replayed output files are byte-identical to `results/t526`, and every F596 number matches. Full replay, no subset. Plan and rule: `plan.md`.

## F596 numbers

Logged is the text of F596 in `findings.csv`. Replayed is from `replay/t526.json`, medians of seeds 570 to 574, percent or points.

| Number | Logged A / B | Replayed A / B | Match |
|---|---:|---:|---|
| Type share fall, f 0 to .15 | 37.3 / 41.7 | 37.3 / 41.7 | yes |
| Fall at every seed, range | every seed | 36.4 to 38.4 / 41.0 to 42.9 | yes |
| Voynich type share | 50.4 / 49.6 | 50.4 / 49.6 | yes |
| Regular types, s 2, f 0 | 80.8 / 77.5 | 80.8 / 77.5 | yes |
| Regular types, s 2, f .06 | 60.1 / 52.7 | 60.1 / 52.7 | yes |
| Regular types, s 2, f .15 | 43.5 / 35.7 | 43.5 / 35.7 | yes |
| Regular types, s 0, f 0 | 78.4 / 76.5 | 78.4 / 76.5 | yes |
| Deck s 0 to 2 at f 0, median | 1-2 | 2.4 / 1.0 | see below |
| Types match near f (interpolated) | .11 / .08 | .113 / .076 | yes |
| Tokens match best at f (of 0, .06, .15) | .15 / .06 | .15 / .06 | yes |
| T518's T509 B row reproduced | yes | yes (87.2 / 52.7 and ranges) | yes |
| Voynich rows reproduced | yes | yes (80.8 / 50.4, 85.0 / 49.6) | yes |
| f .06 B seed 480 byte-identical | yes | yes | yes |

## Result files

| File in `results/t526` | Against `replay/` |
|---|---|
| `t526.json` | byte-identical; 239 of 239 values equal (`compare.csv`) |
| `t526.md` (controls, medians, paired differences, verdict) | byte-identical |
| `controls.md` | byte-identical |
| `t526.svg` | byte-identical, host footnote included |
| A and B f .15 seed 570 `.lines.jsonl` and `.layout.json` (4 files) | byte-identical |

`plan.md` is written by hand and was not regenerated.

## Commands

The exact commands are in `plan.md`. Each ran under `gtimeout`.

| Step | Exit |
|---|---:|
| `t526_fusion_types.py` through `scripts/t1074_run.py` | 0 |
| `scripts/t1074_t526_graph.py` through `scripts/t1074_run.py` | 0 |
| `scripts/t1074_compare.py` | 0 |

The research checkout was at `816e49d8`. The output is in `replay/run.log`.

Added scripts:

- `scripts/t1074_run.py` runs an old script unchanged with its pool held from 2 workers to 1.
- `scripts/t1074_t526_graph.py` is `t526_graph.py` with the results folder changed to `results/t1074/replay`.
- `scripts/t1074_compare.py` writes `compare.csv`.

## Disagreement with the text

F596 says changing the deck at f 0 "moves it only 1-2 points". The replayed (and originally logged) median shift is 2.4 points in A and 1.0 in B. Single seeds range from 1.7 to 4.1 in A and 0.4 to 2.1 in B. The wording understates the A shift. The verdict is unaffected: the shift stays under 5 points and far below the 37-point fall from joining.
