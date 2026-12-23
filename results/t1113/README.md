# T1113: replay of T819

**Verdict: supported.** T819 reproduces exactly on a replay of its own scripts. All 98 runs were
repeated, with no subset. Every JSON value is equal and t819.csv is byte-identical.
F921 stands. Rule and commands were fixed in [plan.md](plan.md) before any run.

![Gate detections per finding and reading](t1113.svg)

## Decisive numbers

Detections out of 20 (seed 819), and per-draw hits out of 200 draws. Each cell is T819 / replay.

| Finding | Reading | Fixed, producer seed | Fixed, 819 | Binomial | Weak | Binomial, of 200 | Fixed, of 200 |
|---|---|---:|---:|---:|---:|---:|---:|
| F732 | ZL3b opening | 20 / 20 | 20 / 20 | 20 / 20 | 0 / 0 | 199 / 199 | 200 / 200 |
| F732 | ZL3b all-position | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 200 / 200 | 200 / 200 |
| F757 | ZL3b | 20 / 20 | 20 / 20 | 10 / 10 | 8 / 8 | 117 / 117 | 200 / 200 |
| F757 | IT2a | 20 / 20 | 20 / 20 | 13 / 13 | 4 / 4 | 93 / 93 | 200 / 200 |
| F757 | GC2a | 20 / 20 | 20 / 20 | 5 / 5 | 9 / 9 | 88 / 88 | 200 / 200 |
| F763 | ZL3b | 20 / 20 | 20 / 20 | 20 / 20 | 0 / 0 | 200 / 200 | 200 / 200 |
| F763 | IT2a | 20 / 20 | 20 / 20 | 20 / 20 | 0 / 0 | 200 / 200 | 200 / 200 |
| F763 | GC2a | 20 / 20 | 20 / 20 | 20 / 20 | 0 / 0 | 200 / 200 | 200 / 200 |
| F857 | ZL3b A | 20 / 20 | 15 / 15 | 18 / 18 | 2 / 2 | 173 / 173 | 174 / 174 |
| F857 | ZL3b B | 19 / 19 | 19 / 19 | 19 / 19 | 5 / 5 | 183 / 183 | 191 / 191 |
| F857 | IT2a A | 19 / 19 | 19 / 19 | 19 / 19 | 6 / 6 | 180 / 180 | 180 / 180 |
| F857 | IT2a B | 19 / 19 | 19 / 19 | 16 / 16 | 4 / 4 | 168 / 168 | 191 / 191 |

T661 with the goal capped at the ceiling, of 200: 190 / 190 (ZL3b), 189 / 189 (IT2a), 182 / 182 (GC2a).
The calls are unchanged: F732, F763 and F857 backed, F757 flagged.

## Everything compared

| Compared | Count | Differ | Table |
|---|---:|---:|---|
| Values in runs/*.json, without `seconds` | 12,193 | 0 | compare.csv.gz |
| runs/*.log present on both sides | 97 | 0 | files.csv |
| t819.csv cells (file also byte-identical) | 300 | 0 | replay/t819.csv |
| Stored gate results of T653, T661, T679, T765 against the fixed runs | 117 | 0 | compare.out |
| Numbers quoted in T819's README and the F921, F757 and F857 rows | 146 | 1 | [quoted.md](quoted.md) |

## What differs

None of these changes a number that T819's runs give.

* The replay has a t653_fixed.log and a `t653_fixed exit 0` line. T819 committed that run's JSON
  only. The JSON is equal.
* results/t819/README.md:51 says the F757 fixed target was mean + 26 triples: 128, 126, 124. For
  GC2a it was mean + 25.4. results/t661/tables.md:27 shows goal 125, planted 124, excess 25.362:
  the goal was one above the ceiling. T819's own run files hold the same values. The counts, the
  ceiling gap of 0 and the verdict are unaffected.

Not compared: wall times in T819's README and `seconds` in the JSON.
T819's plan.md and tasks.csv row state the method and expected control values, which the fixed runs cover.

## Commands

| Command | Exit |
|---|---:|
| `bash scripts/t1113_run.sh` (98 runs of scripts/t819_gate.py, per-run lines in run.log) | 0 |
| `python3.14 -I -B scripts/t819_report.py results/t1113/replay` (last step of the above) | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1113_compare.py > results/t1113/compare.out` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1113_graph.py > results/t1113/graph.out` | 0 |

The exact command of one run is in plan.md. All 98 runs exited 0. They took 1,213 s of one process,
about 10 minutes on 2 processes.

## Changes to old scripts

None, and no patched copy. `scripts/t1113_run.sh` stands in for `t819_run.sh`, which has another
machine's paths. It runs Python 3.14 where T819 ran 3.13. No result differed, so no run was repeated
under 3.13. No script calls the solver (`solver/` at 73d38a1c). No file over 100 kB is committed;
the replay wrote no generated text or layout apart from the gates' temporary GC conversion, which
is deleted after each run.

The graph imports the repo's scripts/data_graphs.py unchanged.
