# T1128 plan: replay of T430 (F485)

Scope: full replay, no subset. Script `scripts/t430_stroke_junction.py`, unchanged, with its own
seed (430) and constants. It uses the standard library only; one process, no pool.

Command, from the worktree root (`timeout 3600`):

    nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t430_stroke_junction.py \
      ~/Source/voynich-research ~/Source/voynich-log/dl/bible <scratch work dir> \
      ~/Source/voynich-log/dl results/t1128/replay/t430.md > results/t1128/replay/t430.stdout \
      2> results/t1128/replay/t430.stderr

The result file records no command line. The arguments follow the script's usage line
(REPO BIBLES WORK DL OUT.md). Only REPO and OUT affect what the script reads or writes.

Expected run time, from a small step (building the 51 ZL tables: 0.6 s CPU; 50 partition scores:
0.06 s CPU): about 2 minutes CPU, under 15 minutes wall at load average 60 to 100.

Inputs (sha256, identical in voynich-research and dl/ivtff):

- ZL3b-n.txt bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc
- IT2a-n.txt 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5

Python 3.14.7. No solver.

Comparisons: every number in `results/t430/t430.md` and `t430.log` and in the F485 row;
byte comparison of the report. `t430_run1_control_bug.md` and `.log` came from an earlier
version of the script that was not committed, so its control rows cannot be rerun. Its Voynich
and exploratory rows are compared with the replay.
