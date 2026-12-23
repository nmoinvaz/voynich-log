# T1113 plan: replay T819

Committed before any replay run. The rule is the filed one (issue #716).

## Inputs

| Input | Path | sha256 |
|---|---|---|
| ZL3b | ~/Source/voynich-research/voynich_20261028/data/ZL3b-n.txt | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| IT2a | same folder, IT2a-n.txt | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| GC2a | ~/Source/voynich-log/dl/ivtff/GC2a-n.txt | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| Bibles | ~/Source/voynich-log/dl/bible | not read by the gates |

T819's two Python scripts and the modules they import, 100 files under scripts/, are unchanged since its results commit bd599506.
No script calls the Rust solver. For the record, `solver/` is at 73d38a1c and VOYNICH_APPROX is unset.

## Commands

`bash scripts/t1113_run.sh` runs every T819 run, 2 processes at nice -n 10.
Each run is, from ~/Source/voynich-research:

```
uv run -q --no-project --python 3.14 --with numpy python -I -B -u scripts/t819_gate.py \
  . ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl results/t1113/replay/runs TASK MODE [options]
```

| Runs | TASK MODE [options] | Count |
|---|---|---:|
| Primary | t653, t765, t661, t679 in fixed, fixed819, binomial, weak | 16 |
| Exploratory | every line of results/t819/runs/jobs.txt (binomial seeds 8191 to 8199, T661 cap) | 46 |
| Exploratory | every line of results/t819/runs/jobs2.txt (fixed819 seeds 8191 to 8199) | 36 |

Then `python3.14 -I -B scripts/t819_report.py results/t1113/replay` writes t819.csv there.

No T819 script is patched. `t1113_run.sh` replaces `t819_run.sh`, whose paths point at another machine.
T819 ran Python 3.13. This replay uses 3.14, as the coordinator asked.
If a number differs, that run is repeated under 3.13 to find the cause.

## Run time

One step, `t653 fixed`, took 0.48 s in the gate (0.8 s wall) at load 16 on 18 cores.
The same step is 1.63 s in T819's t653_fixed.json.
T819's own gate times put all 98 runs at 62 minutes of one process there.
At the measured ratio that is about 18 minutes here. It is under 1 hour, so the whole of T819 is
replayed with no subset. One short step is a rough ratio.
The timing run's output went to the session scratchpad and was not read.

## What is compared

- Every runs/*.json: every value, except `seconds` (wall time).
- Every runs/*.log: byte for byte, after the output path in the `wrote` line is cut to the file name.
- exits.txt: the same set of lines, in any order.
- t819.csv: cmp.
- The fixed runs against the producers' stored results (T653, T661, T679 tables.md, T765 gate_*.json).
- Every number in T819's README, plan and tasks.csv row, and in the F921, F757 and F857 rows, that
  the runs can give. Wall times are not compared.

Decisive: the fixed819, binomial and weak detections and false calls per reading, the fixed
reproduction, the 200-draw rates quoted in F921, and each bar verdict.
