# T1559: recount of T600

**Verdict: supported.** All 45 deciding rows match, control 1 fails, control 2 passes and the call is control-failed
(`checks.csv`). Under T600's conventions the recount also equals `controls.json` bit for bit: 37 values, none
differing.

| Hand | Pages | Words | Blocks |
|---|---:|---:|---:|
| 1 | 112 | 10,447 | 10 |
| 2 | 46 | 10,773 | 10 |
| 3 | 31 | 11,685 | 11 |

| Value | T600 | Recount | First pass |
|---|---:|---:|---:|
| Control 1, share of `rho` under .3 in size | 64.0% | 64.0% | 63.0% |
| Exact share on 10 blocks, any order | .61 | .6131 | .6131 |
| Control 2, median `rho` | +.62 | +.624 | +.388 |

## The one open step that matters

Control 2 passes only because of a rule the report does not state. The plan swaps a hand-1 line for a hand-2 line of
the same word count (`results/t600/plan.md:54`). 21 of 1,477 hand-1 lines have no such line, 17 of them in block 10.
The code takes the nearest word count (`scripts/t600_practice_hand.py:83`).

My first pass kept those lines unchanged, and control 2 failed (median +.388, block 10 +.148 against +.184). With every
other step set to T600's and only this one left open, the median is +.370 (`steps.csv`, `without_nearest`).

The code's rule is the closer one to the planned trend. The unmatched lines in block 10 hold about 370 of its 1,000
words, so keeping them leaves that block well under its 50% share. The swap also shortens the text to 10,359-10,430
words, so it is not strictly in place. Block count stays 10 in every draw.

The pass is narrow: the median is .024 above the .6 bar, about 1.4 bootstrap standard errors. The call would not
change either way, since control 1 fails.

## Method

- `plan.md` was pushed first, then the first-pass counts (`blind/counts.json`, commit 75dad22b), then T600's code was
  read.
- `scripts/t1559_recount.py` runs the first pass, the reviewed conventions, or any subset. `reviewed/` judges.
  `without_*/` leave out one step each. Steps are in `unstated.csv`.
- Hands 1 to 3 are not scored, as in T600, so no `rho` or `p` is computed for their binding-order series. T600 logged
  no such value. The 2,000-permutation `p` was built and checked only on known inputs (1/2,001 on a rising series,
  1 on a falling one).
- Loader: T600's `zl_lines`, `gates.py` and `t459_hands.py` have not changed since T600 ran, so the logged and
  committed loaders are the same. `zl_lines` reads a ZL3b path that is not in the repo; I used `dl/ivtff/ZL3b-n.txt`.
- No value depends on set order, so hash seeds were not varied.
- Ran on the Mac mini with python3.14, not the runner named in the issue. Solver at 73d38a1c, not used.

## Exposure

No t600 or t595 script was opened before the first-pass counts were pushed. Notes from earlier recounts by the same
runner describe `vx.py` and `t130_133.zl_lines` and record `t459_hands.py` as partly read. T600 imports all three, so
my first-pass line cleaning and glyph units are not independent of them (marked "notes" in `plan.md`). The notes do
not mention `gates.py`. T600 imports none of the T111, T397, T641, T286 or T343 code.

## Text slips in T600's files

1. `results/t600/plan.md:50` gives `Random(6001)` for the page shuffles. The code uses `Random(60001)`
   (`scripts/t600_practice_hand.py:113`).
2. `results/t600/plan.md:54` says "the same word count". The code falls back to the nearest count
   (`scripts/t600_practice_hand.py:83`).

## Commands

`<scratch>` is a temporary folder outside the repo.

| Command | Exit |
|---|---:|
| `scripts/t1559_run.sh ~/Source/voynich-log/dl results/t1559` | 0 |
| `scripts/t1559_run.sh ~/Source/voynich-log/dl <scratch>/rerun` | 0 |
| `python3.14 -I -B scripts/t1559_checks.py . results/t1559` (and on `<scratch>/rerun`) | 0 |
| `diff -r -x plan.md -x README.md -x unstated.csv results/t1559 <scratch>/rerun` | 0 |

The checks script was run again on both folders after its gate rows were relabeled "same outcome" and the bit for
bit comparison was added. The first-pass
`blind/counts.json` of both runs is byte-identical to the one committed before the code was read.
