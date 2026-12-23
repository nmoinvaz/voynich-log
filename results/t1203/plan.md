# T1203: replay of T600 (plan, written before any replay run)

## Scope

The full T600 run. No subset. T600's only committed script is scripts/t600_practice_hand.py, run unchanged.
It uses no pool, no solver and no js(), so no wrapper is needed and no drift value is involved.

## Commands

Run from the worktree root (origin/main 1ac990c1), one process at nice -n 10.

    PY="nice -n 10 uv run -q --no-project --with numpy python -I -B -u"
    ARGS="~/Source/voynich-research ~/Source/voynich-log/dl/bible /private/tmp/claude-501/t1203/work ~/Source/voynich-log/dl results/t1203/replay"
    $PY scripts/t600_practice_hand.py $ARGS controls > results/t1203/replay/controls.log
    $PY scripts/t600_practice_hand.py $ARGS score

The second command must refuse to score, because the registered control failed. numpy is given as the brief says.
Seeds are the script's own (60001, 6000).

## Data

ZL3b-n.txt, sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc,
identical in the research checkout and in dl/ivtff.

## Run time

One order of hand 1 (10 blocks) took 0.12 s. The 600 control orders and the hand-2 blocks should take about 2 minutes.
Cap: 20 minutes.

## Comparison

- controls.json, controls.md and controls.log, byte for byte against results/t600/.
- Every number in those files and in the F683 row of findings.csv.
- The null values for 10 blocks (P(|rho| < .3), SD, P(rho >= .6), 95th percentile) have no committed script.
  scripts/t1203_compare.py enumerates all 10! orders exactly. This is a check of the text and draws no new sample
  of the manuscript.

## Verdict

The issue's rule: supported if every decisive number reproduces exactly or the files are byte-identical.
