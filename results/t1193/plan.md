# T1193 plan: replay T831

Issue #796. Full scope, no subset. The rule is the one on the issue.

## Commands
`scripts/t1193_run.sh`, one process at nice -n 10, BLAS threads 1. It runs

    uv run -q --no-project --with numpy python -I -B scripts/t831_squares.py ~/Source/voynich-research ~/Source/voynich-log/dl results/t1193/replay STEP
    STEP: reader, gates, controls 0/3, controls 1/3, controls 2/3, merge, score

then `scripts/t1193_t831_graph.py`, a copy of `scripts/t831_graph.py` whose only change is the output folder
(`results/t831` to `results/t1193/replay`). `t831_squares.py` runs unchanged. Seeds are its own (`Random("831:...")`).
No multiprocessing, no solver, no `t156_161` import.

Inputs: research checkout at 816e49d8 (ZL3b-n, IT2a-n, Naibbe ciphertext), `dl/bible/Latin.xml`,
the committed `results/t795/texts`.

## Run time
One simulated ZL3b corpus with its square count takes .028 s (20 draws, no manuscript S).
Expected total is 10 to 20 minutes, under the 1 hour limit.

## Compare
Every file in `results/t831` (CSV and logs byte for byte, `squares.svg`) and every number in its README
and in F919. `scores.csv`, `beside.csv`, `controls.csv`, `gates.csv`, `verdicts.csv` are decisive.
The chart footnote prints the host, so a difference in that line alone is not decisive.
