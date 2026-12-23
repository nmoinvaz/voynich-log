# T1238 plan: replay of T805

Issue #841. Branch runs/i841-t1238 from origin/main. Coordinator Mac, one process at nice -n 10. Committed before any replay run.

## Commands

`bash scripts/t1238_run.sh` under `gtimeout 3600`. It runs, in order, with `py` = `nice -n 10 uv run -q --no-project python -I -B`, `IVTFF=~/Source/voynich-log/dl/ivtff`, `OUT=results/t1238/replay`:

1. `py scripts/t805_strings.py IVTFF OUT selftest`
2. `py scripts/t805_strings.py IVTFF OUT calibrate ZL3b`, then `IT2a`
3. `py scripts/t805_strings.py IVTFF OUT gate ZL3b`, then `IT2a`
4. `py scripts/t1238_serial.py IVTFF OUT placebo ZL3b`, then `IT2a` (T805's script with its 4-worker pool replaced by a serial one)
5. `py scripts/t805_strings.py IVTFF OUT score`
6. `py scripts/t805_report.py OUT`

T805's `plan.md` and `plan.sha256` are copied into OUT first, because the script refuses to run without them. Seeds are the script's own (805, 8050, T795's 20 Timm seeds). No solver. No extra packages.

## Run time

Time step (`time ZL3b`, writes nothing): 200 null bases in 6.2 s at load 11. That gives about 30 s per 1,000 bases, 11 minutes per placebo reading and about 25 minutes in all. This is under 1 hour, so the replay is full, with no subset.

## Scope and rule

Every number in results/t805/REPORT.md and in the F898 row of findings.csv. Files compared byte for byte against results/t805: calib, gate, placebo, score.json, REPORT.md, t805.svg. The SVG footnote records the host, so it may differ there. Verdict: supported if every decisive number reproduces exactly; refuted if one differs; undecided if a script cannot run.

No script imports t156_161.py, so hash-seed drift does not apply.
