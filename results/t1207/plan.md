# T1207: replay of T658 (plan, written before any replay run)

## Scope

The full T658 run. No subset. Both scripts run unchanged: scripts/t658_screen.py and scripts/t658_pairs.py.
They read their arguments at import, so they get the four paths T658's README states. No solver, no pool.
Seeds are the scripts' own (658). numpy is needed by an imported module.

## Commands

scripts/t1207_run.sh, from the worktree root (origin/main c37423a0), one process at a time at nice -n 10.
It is a new wrapper that only redirects output and records exit codes. It patches nothing.

    PY="nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B"
    ARGS="~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl"
    $PY scripts/t658_screen.py $ARGS                  > results/t1207/replay/screen.md
    $PY scripts/t658_pairs.py  $ARGS --original       > results/t1207/replay/controls.md   # exit 1 expected
    $PY scripts/t658_pairs.py  $ARGS                  > results/t1207/replay/tables.md
    $PY scripts/t658_screen.py $ARGS --mutate=self    # exit non-zero expected
    $PY scripts/t658_pairs.py  $ARGS --mutate=M       # M in bh reverse target cutoff tie, non-zero expected

t658_pairs.py makes a temporary folder inside results/t658/ for the rendered GC file and removes it.
It writes no result there.

## Data

| File | sha256 |
|---|---|
| voynich-research ZL3b-n.txt (same as dl/ivtff) | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| voynich-research IT2a-n.txt (same as dl/ivtff) | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |
| dl/ivtff/GC2a-n.txt | b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f |

## Run time

Measured on one small step: loading ZL and its exact profile took 0.32 s, and one single-pair draw with its tests
0.003 s. The 89 x 20 single plants come to about 6 s. With the joint controls, expect under 10 minutes in all.
The timing step used the blind (sorted-middle) ZL lines and printed only the two times.

## Comparison

- controls.md and tables.md, byte for byte against results/t658/.
- screen.md against the eligibility list at the end of results/t658/plan.md.
- Every number in results/t658/ (README, amendment) and in the F740 row of findings.csv, by scripts/t1207_compare.py.

## Drift

Neither script computes a drift rho or p with js(), so no value depends on the hash seed.

## Verdict

The issue's rule: supported if every decisive number reproduces exactly or the files are byte-identical.
