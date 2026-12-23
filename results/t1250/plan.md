# T1250 plan: replay of T916 (#853)

Written before any replay output was compared or read.

## Scope
Full replay, no subset. `scripts/t916_quota.py` and `scripts/t916_graph.py` run unchanged, with their own seeds, into `results/t1250/replay/`. One process at nice 10, `OMP_NUM_THREADS=1`. No multiprocessing, no solver.

## Commands
`scripts/t1250_run.sh`, capped at 3600 s. In order:

    t916_quota.py ~/Source/voynich-research DL OUT reader
    ... gates i            (i = 0..3)
    ... controls k/4       (k = 0..3)
    ... merge
    ... det results/t916 <4 gate files> <4 control parts>
    ... score
    ... beside
    t916_graph.py OUT
    ... dry 1, dry 3       (200-copy plant pilot, B cells, not decisive)

Python 3.14.7, numpy 2.5.5. No other package.

## Inputs
* `OUT/plan.md` and `plan.sha256` are copies of T916's (score checks them).
* DL: the script reads `bible-corpus/bibles/` and `verse/`. This machine has `dl/bible/` and no `bible-corpus/`, so the wrapper links a scratch DL folder to `dl/bible` and `dl/verse`. If any control differs, the corpus is the first suspect.
* `det` compares the replay against T916's committed files. T916 compared two runs of its own; the output format is the same.

## Timing
One control stretch 7.5 s including corpus load. Gates on IT2a-B: 10 copies 10 s, one analyze 13 s, one copy 2.7 ms. Expected total 20 to 35 minutes.

## Decisive
Every number in `results/t916` (CSV files, verdict.txt, README tables and text) and in F1006. Byte identity of the CSVs, verdict.txt and t916.svg. The dry pilot has no committed output, so only its pass/fail statement is checked. No drift rho or p is involved.

The verdict rule is the issue's: supported if every decisive number reproduces exactly.

## Revisions
Solver not used (last solver commit 73d38a1c).
