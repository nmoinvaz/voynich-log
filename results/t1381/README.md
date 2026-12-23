# T1381: recount of T188 (issue #984)

**Verdict: supported.** Under T188's convention, all twelve table values match and the call
follows. A and B are at or below .5 and wrapped Latin is at or above .8.

## Judged values (own draws, reviewed convention)

| Text | Pairs across | Excess across | Excess within | Ratio |
|---|---:|---:|---:|---:|
| Latin, T188 | 6,803 | +.178 | +.163 | 1.09 |
| Latin, recount | 6,803 | +.179 | +.165 | 1.09 |
| A, T188 | 1,443 | -.001 | +.033 | -.03 |
| A, recount | 1,443 | -.001 | +.028 | -.02 |
| B, T188 | 2,384 | +.016 | +.058 | .28 |
| B, recount | 2,384 | +.015 | +.056 | .27 |

Tolerances and passes are in `checks.csv`. No row fails.

Run with T188's own seeds, the recount reproduces every printed digit (`loaders.csv`). This uses
the committed loader, which keeps braced letters. The loader from before T155 deletes them and
does not reproduce the report (Latin 6,801 pairs, B 2,385).

## Blind pass

Committed before T188's code was read (`blind.csv`, commit e0839161). It does not match the pair
counts, because the report leaves the parse and the Latin cut open.

| Text | Pairs across | Ratio, 20 draws | Ratio, 1,000 draws |
|---|---:|---:|---:|
| Latin | 3,321 | 1.08 | 1.03 |
| A | 1,317 | -.01 | -.00 |
| B | 1,979 | .24 | .26 |

The call was the same: A and B below .5, Latin above .8.

The blind Latin reader had a bug. Its `<seg` pattern also matched the `<segmentation>` header tag,
so the blind control starts with header text (`scripts/t1381_recount.py`, function `latin`). The
judged script uses a different reader and is not affected. The pushed blind files are unchanged.

## Unstated steps

`unstated.csv` lists 13. `effects.csv` swaps one step at a time. No swap changes the call: across
them A stays at or below .02, B at or below .29 and Latin at or above 1.04.

Two points matter for reading the table:

- The Latin pair count of 6,803 depends on the seed of the width draws. Seed 5 gives 6,791.
- Voynich pairs across breaks include paragraph breaks. Within paragraphs only, B is .25 and A
  stays below zero.

## Text slips

None found in T188's section, task row or F190.

## Commands

Python 3.14, standard library, one process, nice 10. Each script ran twice; `cmp` found all six
output files identical.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1381_recount.py ~/Source/voynich-log/dl results/t1381` | 0 |
| `python3.14 -I -B scripts/t1381_recount.py ~/Source/voynich-log/dl <scratch>` | 0 |
| `python3.14 -I -B scripts/t1381_reviewed.py ~/Source/voynich-log/dl results/t1381` | 0 |
| `python3.14 -I -B scripts/t1381_reviewed.py ~/Source/voynich-log/dl <scratch>` | 0 |

The first `--probe` run exited 1: it sorted page names and failed on `fRos`. It now keeps file
order.

## Exposure and departures

- This runner had read `t156_161.py`, `t130_133.py` (`zl_lines`), `vx.py`, `t170_176.py` and
  `t162_169.py` in earlier tasks. None is T188's script, but the first three are among its
  imports. Their code was not remembered here, and the blind parse was written from the plan.
- The issue names surface-laptop-4 and Python 3.10. The coordinator assigned a Mac and Python 3.14.
- T188 reads `voynich_20261028/data/ZL3b-n.txt`, which is not in the worktree. The recount reads
  `dl/ivtff/ZL3b-n.txt` (sha256 in `plan.md`).
