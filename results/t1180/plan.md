# T1180 · Plan

Issue #783. Replay of T754 (F850). Branch runs/i783-t1180. Written before any replay output.

## Inputs

* Scripts: `scripts/t754_join.py`, unchanged, from origin/main (a243163e).
* Patched copies, output path only: `scripts/t1180_t754_run.sh` (also reads scripts from this worktree) and `scripts/t1180_t754_graph.py`.
* Data: `~/Source/voynich-log/dl`, `~/Source/voynich-research` at 816e49d8.
* Python 3.14.7, numpy, `PYTHONHASHSEED=0`, `-P -s -B` as in the old run script. `-I` is not used because it would drop the hash seed.
* No solver. The join script uses no process pool. Seeds are in the script (`754|READING|c`).

## Commands

In order, one at a time, into `results/t1180/replay/`:

    r=scripts/t1180_t754_run.sh
    $r fixture; $r fixture --mutate=NAME    # NAME: drawing, count, edge, shrink
    $r repro
    $r gate ZL 0; $r gate ZL 1; $r gate GC2a 0; $r gate GC2a 1
    $r gate_report
    $r score ZL; $r score GC2a
    $r report
    python -P -s -B scripts/t1180_t754_graph.py

The run script names each log after the phase and its arguments, so gate logs are `gate_ZL_0.log` and so on.
The old folder has one `gate_ZL.log` per reading. It is compared by content.

## Run time

The repro phase took 18 s (load average about 14). It was run once into a temporary folder for timing.
The full replay is expected to take under 15 minutes. No subset is declared.

## Comparison

Byte comparison of every file in `results/t754` except `plan.md` and `README.md`. Every number in `README.md` and F850
is checked against the replayed JSON and tables. Fixture logs carry script paths in tracebacks, so they are compared
with the paths normalized. The joined and random-join values are all z, SE, counts and ratios; none uses the hash-sensitive `js()` drift.

## Amendment (during `gate ZL 0`)

The 15 minute estimate was wrong: it extrapolated from the repro phase, which computes far fewer cells.
One gate copy takes about 3 minutes on this loaded Mac, so the full replay will take about 2 hours.
By then the first four ZL gate copies had been printed. No subset is chosen after seeing them; the full replay continues.
The background run has a 50 minute cap that only stops the sequencing shell. The remaining phases are then
run in the same order by `/private/tmp/claude-501/t1180_rest.sh`, which skips phases that have a done file.
