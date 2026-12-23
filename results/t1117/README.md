# T1117: replay of T705

Verdict: **supported**. T705's committed script, run unchanged on the current data with its own seed (`Random(705)`, `PYTHONHASHSEED=0`), reproduces every number. All 11 result files are byte-identical to `results/t705/` (`cmp`), and all 266 values in the four JSON files match. The F788 figures (23 against 19.1, O/E 1.20, p .16 for ZL; 27 against 19.9, O/E 1.36, p .034 for IT2a; inside-paragraph 2.23 and 2.60; the gate at 20 of 20 with the cut at +36% against +37% planted) all match.

This replays T705's arithmetic on its own inputs. It does not test whether the opening pairs cross a paragraph break; F788 stays undecided.

## Inputs

ZL3b-n.txt `bf5b6d4a...ccafc` and IT2a-n.txt `7f27a8b0...fb5` (full hashes in plan.md; the same hashes as T806's plan). Solver not called (`git log -1 --format=%h -- solver` is 71c3a35b).

## Commands and exit codes

| Command | Exit | Time |
|---|---|---|
| `python scripts/t705_break.py ... fixture` (alone, before the plan's run) | 0 (`fixture ok`) | 0.2 s |
| `bash scripts/t1117_run.sh gate` (ZL3b and IT2a in parallel, nice -n 10) | 0 (both readings) | 1 s |
| `bash scripts/t1117_run.sh score` | 0 (both readings) | 3 s |
| `bash scripts/t1117_run.sh report` | 0 | 0 s |
| `uv run -q --python python3.14 python -I -B scripts/t1117_compare.py $PWD` | 0 | 266 values, 0 differ |

The fixture was run directly as `PYTHONHASHSEED=0 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -I -B scripts/t705_break.py . dl/bible scripts dl <out> fixture`. `gate` runs it again.

Wrapper and helpers, all new, nothing old changed:

- `scripts/t1117_run.sh`: `t705_run.sh` with its script and output paths pointed at the worktree and `python -P -s -B` changed to `python -I -B`.
- `scripts/t1117_time.py`: the run-time measurement in plan.md.
- `scripts/t1117_compare.py`: writes `compare.csv` (every JSON value, old against replay) and `f788.md`.
- `results/t705/notes.md` was copied into `results/t1117/replay/` before `report`, because `t705_break.py report` reads notes.md from its output folder.

## File comparison

| File | cmp with results/t705 |
|---|---|
| gate_ZL3b.json, gate_IT2a.json | identical |
| gate_ZL3b.log, gate_IT2a.log | identical |
| score_ZL3b.json, score_IT2a.json | identical |
| score_ZL3b.log, score_IT2a.log | identical |
| report.log | identical |
| t705.md | identical |
| notes.md (copied input) | identical |

`done.*.txt` (run timestamps from the wrapper) have no T705 copy and are not compared. No replayed file exceeds 100 kB (largest 4,150 bytes), so all are committed; `replay/texts.sha256` lists their hashes.

## Gate numbers (decisive: calls and counts)

| Reading | Breaks | Exact E | Null mean | Null sd | Cut | Target | Completed | Detected | False | T705 = replay |
|---|---|---|---|---|---|---|---|---|---|---|
| ZL3b | 516 | 19.1133 | 19.0969 | 3.4150 | 26 | 26 | 20 | 20 | 1 | yes |
| IT2a | 550 | 19.8995 | 19.9033 | 3.5696 | 27 | 27 | 20 | 20 | 1 | yes |

## Observed numbers (decisive)

| Reading | Unit | O | E | p | Rows | T705 = replay |
|---|---|---|---|---|---|---|
| ZL3b | break_all | 23 | 19.1133 | 0.1615 | 516 | yes |
| ZL3b | break_A | 6 | 5.4881 | 0.4800 | 120 | yes |
| ZL3b | break_B | 17 | 13.6252 | 0.1585 | 396 | yes |
| ZL3b | inside_all | 23 | 10.2911 | 0.0001 | 669 | yes |
| ZL3b | inside_A | 6 | 2.8504 | 0.0368 | 202 | yes |
| ZL3b | inside_B | 17 | 7.4407 | 0.0001 | 467 | yes |
| IT2a | break_all | 27 | 19.8995 | 0.0337 | 550 | yes |
| IT2a | break_A | 7 | 5.7142 | 0.3346 | 139 | yes |
| IT2a | break_B | 20 | 14.1853 | 0.0402 | 411 | yes |
| IT2a | inside_all | 22 | 8.4741 | 0.0001 | 680 | yes |
| IT2a | inside_A | 6 | 3.0386 | 0.0508 | 209 | yes |
| IT2a | inside_B | 16 | 5.4355 | 0.0001 | 471 | yes |

Each row compares the full score record, including the seven per-pair counts and expectations; the 266 values are in `compare.csv`.

## F788 figures

| Figure | F788 or T705 | Replay | Match |
|---|---|---|---|
| ZL breaks | 516 | 516 | yes |
| ZL O | 23 | 23 | yes |
| ZL E | 19.1 | 19.1 | yes |
| ZL O/E | 1.20 | 1.20 | yes |
| ZL p | .16 | .16 | yes |
| IT2a O | 27 | 27 | yes |
| IT2a E | 19.9 | 19.9 | yes |
| IT2a O/E | 1.36 | 1.36 | yes |
| IT2a p | .034 | .034 | yes |
| ZL inside O/E | 2.23 | 2.23 | yes |
| IT2a inside O/E | 2.60 | 2.60 | yes |
| ZL B O/E | 1.25 | 1.25 | yes |
| IT2a B O/E | 1.41 | 1.41 | yes |
| ZL A O/E | 1.09 | 1.09 | yes |
| IT2a A O/E | 1.23 | 1.23 | yes |
| ZL inside p | .0001 | .0001 | yes |
| IT2a inside p | .0001 | .0001 | yes |
| ZL gate detected | 20 | 20 | yes |
| IT2a gate detected | 20 | 20 | yes |
| ZL cut | 26 | 26 | yes |
| IT2a cut | 27 | 27 | yes |
| ZL verdict | undecided | undecided | yes |
| IT2a verdict | crosses | crosses | yes |
| cut over E, ZL | +36% | +36% | yes |
| planted ratio, ZL | +37% | +37% | yes |
| per-pair break counts range | 0-7 | 0-7 | yes |

Verdicts: ZL3b undecided (decides), IT2a crosses, both as in T705.
