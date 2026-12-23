# T1063 plan: replay of T458

Written before any run. Issue #666 holds the rule.

## Commands

`scripts/t1063_run.sh DL` runs, from the repository root:

```
t458_selfcite.py   REPO BIBLES WORK DL results/t1063/replay
t458_signatures.py REPO BIBLES WORK DL results/t1063/replay
t458_classifier.py REPO BIBLES WORK DL results/t1063/replay measure
t458_classifier.py REPO BIBLES WORK DL results/t1063/replay controls
t458_classifier.py REPO BIBLES WORK DL results/t1063/replay selfcite
t458_classifier.py REPO BIBLES WORK DL results/t1063/replay voynich
t458_report.py     results/t1063/replay
```

Each is `nice -n 10 uv run ... python -I -B`. `REPO` is `~/Source/voynich-research`, `BIBLES` is
`~/Source/voynich-log/dl/bible`, `WORK` is an empty temporary folder that T458 does not use.
Seeds and arguments are the scripts' own. No script is patched. The classifier and the generator start
their own pool of 2 workers.

## Inputs

T458's three public repositories are not in `dl/` on this machine. They were cloned into a scratch
folder `DL` at the commits in `results/t458/sources.md`. All 12 script inputs with a recorded sha256
match it: 7 files of Parisel's code and 5 of Gaskell and Bowern's data and results. The other 4
recorded hashes are of paper files (`t458_parisel`, `t458_gaskell_paper`), which no script reads and
which were not fetched.

The scripts, their local imports and `results/t458/` are unchanged since T458's commit f43817f4. The
ZL3b and Timm archive files in `voynich-research` have no commit after 2026-12-16.

## Environment

T458 recorded no library versions. The replay pins Python 3.14, numpy 2.5.5, scikit-learn 1.10.0 and
scipy 1.18.1. A difference confined to the forest scores would point to this first.

## Time and scope

`scripts/t1063_time.py` measured one small step of each kind and printed only times:

| Step | Time, one process |
|---|---:|
| generator, 1 seed of 2,800 lines | 1.01 s |
| measure table, 1 text, 100 draws | 0.98 s |
| forest fit, 2,000 trees | 0.87 s |

About 450 tables and 400 fits give about 15 minutes of one process. That is under 1 hour, so the
replay is full. No subset.

## Comparison

- Every file T458's scripts write is compared byte for byte with `results/t458/`, and the JSON files
  also value by value: `selfcite.json`, `signatures.json`, `signatures.md`, `measures.json`, the three
  `classifier_*.json`, `classifier.md`, `t458.svg`.
- Every number in `t458.md` and in the F741 row of `findings.csv` is checked against the replayed
  outputs. `plan.md` and `sources.md` are hand-written input records, not outputs.
- Decisive numbers: the S0 calibration, the signature counts and their checks, controls C1-C6, and the
  P scores of the generator seeds and of Voynich A and B.
