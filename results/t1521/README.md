# T1521: recount of T202

**Verdict: supported.** All deciding rows in `checks.csv` pass: 16 values in the report table, the
12 that F204 repeats, and four p < .01 gates. T202's own result stays undecided.

| Text | Turns | Observed | Null mean | p | T202 observed / null / p |
|---|---:|---:|---:|---:|---|
| Latin control | 481 | 0.777 | 0.859 | 0.005 | 0.777 / 0.859 / 0.005 |
| Timm | 53 | 0.728 | 0.862 | 0.005 | 0.728 / 0.862 / 0.005 |
| Voynich A | 100 | 0.824 | 0.852 | 0.005 | 0.824 / 0.853 / 0.005 |
| Voynich B | 68 | 0.805 | 0.820 | 0.060 | 0.805 / 0.820 / 0.055 |

The control passes. A passes, B does not, and Timm passes, so the call follows.

## Blind pass

`scripts/t1521_recount.py`, pushed in e4d88050 before the reviewed code was opened (`blind.csv`).
It matched Timm and A within tolerance, and gave the same four calls. It did not match Latin (2,636 turns
against 481, all verses used; observed .772 against .777) or the B turns (61 against 68). The reasons
are in `unstated.csv`.

Before that commit I read the T202 and T1521 rows, F204, the report and the docstring at the top of
`scripts/t201_205.py`.

## Judged run

`scripts/t1521_judge.py` applies the reviewed code's conventions to the same data, with its own
null seed and 200 draws, the count the reviewed code ran. `variants.csv` turns each convention off
in turn. No call changes under any of them.

`scripts/t1521_replay.py` then runs the reviewed `t202` function. Its table (`replay.txt`) is
identical to the T202 section of `results/t201_205.md`.

The committed loader keeps the letters inside braces, and the logged values reproduce with it.

## Runs

Python 3.14, standard library, one process at nice 10. Data: `dl/ivtff/ZL3b-n.txt` (identical to
the archive's `voynich_20261028/data` copy), `dl/bible/Latin.xml` and the archive's
`timm_generated_text.txt`.

    python3.14 -I -B scripts/t1521_recount.py IVTFF LATIN TIMM
    PYTHONHASHSEED=K python3.14 -B -s scripts/t1521_judge.py IVTFF LATIN TIMM OUTDIR
    PYTHONHASHSEED=K python3.14 -B -s scripts/t1521_replay.py ARCHIVE BIBLES <scratch> DL

`runs.log` has the exit codes and `cmp` results for two blind runs and hash seeds 0 to 4. All
exit 0 and all outputs are identical. The replay first failed on import, because the reviewed
modules read four arguments; the wrapper now passes four.

## Text against code

- The T202 row (`tasks.csv:203`) takes "last paragraph of page i and first of page i+1, both >= 20
  words". `scripts/t201_205.py:89` drops shorter paragraphs first, so an earlier or later
  paragraph stands in. Read literally, B has 62 turns, p .020. The calls do not change.
- The report (`results/t201_205.md:16`) does not say that the Latin control stops at 400 pages,
  that fRos is left out, or that Timm's pages are 200-word blocks.

A "turn" here is any two consecutive page entries in the transcription. That includes facing pages,
which involve no turning of a leaf.
