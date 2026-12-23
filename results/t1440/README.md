# T1440: independent recount of T672 (folded-text mirror test)

**Verdict: supported.** Under `fold.py`'s conventions, every deciding value matches and every call
follows: no pattern in F1, F2 or F3, controls pass, T672 refuted.

The F3 call (glyphs mirrored within a line) is not robust. It turns on choices that neither the
report nor the task row states. See "F3" below.

## Checks

`checks.csv` compares each cell of `scripts/fold_result.md` and the control outcomes. F750's nine
1st percentiles (`findings.csv:751`) are cells of that report.

| Deciding rows | Count | Failed |
|---|---:|---:|
| Exact: Voynich and plain Latin pairs, mirror, nulls, difference | 30 | 0 |
| Draw-based: nine 1st percentiles, planted pairs, mirror, nulls, difference | 24 | 0 |
| Calls: nine patterns, three controls | 12 | 0 |

The overall call, refuted, follows from the twelve call rows.

The F4 rows do not decide. All 22 match, including the control failure in F751
(`findings.csv:752`).

The nine 1st percentiles of F1-F3:

| Text | Fold | T672 | Recount mean | Recount sd |
|---|---|---:|---:|---:|
| Voynich | F1 | -.0053 | -.00527 | .00017 |
| Voynich | F2 | -.0021 | -.00198 | .00010 |
| Voynich | F3 | -.0002 | -.00018 | .00013 |
| Plain Latin | F1 | -.0139 | -.01386 | .00014 |
| Plain Latin | F2 | -.0023 | -.00227 | .00003 |
| Plain Latin | F3 | -.0080 | -.00814 | .00015 |
| Planted Latin | F1 | +.0276 | +.02760 | .00118 |
| Planted Latin | F2 | +.0436 | +.04294 | .00256 |
| Planted Latin | F3 | +.0034 | +.00412 | .00085 |

The largest draw-based gap is 2.5 sd (planted F1 distance null).

**Tolerance note.** The plan compares T672 with the mean of 200 reruns but takes SE_own as the sd of
one run. That is looser than the issue's rule by about 40%. `checks.csv` also gives the strict
tolerance (SE_own = sd / sqrt(200)). Nothing fails under it either.

## Blind pass

The counts in `blind/` were pushed before `fold.py` was opened. They follow `plan.md`. The pair
counts and several values differ from T672 because the report states no parse or null.

| 1st percentile | F1 | F2 | F3 |
|---|---:|---:|---:|
| Voynich, blind | -.0071 | -.0013 | **+.0006** |
| Plain Latin, blind | -.0119 | -.0025 | -.0088 |
| Planted Latin, blind | +.1222 | +.1372 | +.1289 |

Read blind, F3 shows a pattern and its control passes.

`unstated.csv` lists each step where `fold.py` took a choice the plan did not, with its effect
measured one step at a time (`toggles.csv`).

## F3

`f3.csv`, Voynich F3 over 200 bootstrap seeds:

| Change from `fold.py` | Seeds with 1st percentile above 0 | Range |
|---|---:|---|
| none | 17 | -.00050 to +.00015 |
| `{...}` letters kept | 176 | -.00031 to +.00043 |
| position null from the whole text | 200 | +.00095 to +.00168 |

* The point estimate is above both nulls in every case (mirror .0922, nulls .0884 and .0900 under
  `fold.py`).
* Even under `fold.py`, the sign of the 1st percentile depends on the bootstrap seed.
* The planted control for F3 is weak under `fold.py`: +.0041, sd .0009.

## Loader

`fold.py` has one commit and already deletes `{...}` letters, so the loader as logged is the
committed one. Keeping the letters, as other loaders here have since T796, gives these beside it:

| Voynich | Pairs | Difference | 1st percentile |
|---|---:|---:|---:|
| F1 | 68760 | -.0023 | -.0054 |
| F2 | 16320 | -.0001 | -.0021 |
| F3 | 76691 | +.0025 | +.0001 |

## Text slips

1. `scripts/fold.py:4` says F1 uses words of length 4 or more. F1 scores every word of 2 or more
   glyphs (`scripts/fold.py:89-92`). Only the planting applies the length limit
   (`scripts/fold.py:67`).
2. `findings.csv:751` says glyphs mirrored within a line are no more alike than their nulls. The
   mirror rate (.0922) is above both nulls (.0884, .0900). Only the bootstrap bound is below 0.

Not a T672 file: issue #1043 calls F751 a T671 finding. It is T672's page-fold row
(`findings.csv:752`).

## Independence

* Before the blind counts were pushed, only `scripts/fold_result.md`, T672's task row, F750 and the
  issue were read for T672. `fold.py` and T672's logs were not opened.
* The Latin file was found from ledger rows and result notes that name Macer.
* Read in earlier tasks: `t156_161.py`, `zl_lines`, `vx.py`, `t170_176.py`, `t162_169.py`,
  `t130_133.py`, `t184_192.py`, `t193_200.py`, `t082_herbal_ab.py`, `t083_ab_bimodal.py`,
  `t201_205.py`, `t086_087_line_shape.py`, `t252_joins.py`, `scorecard.py`, `mx.py`. None is
  `fold.py`.

## Commands

Run on the Mac mini with Python 3.14, not the runner and version the issue names. Each ran as one
process at `nice -n 10`.

| Command (`python3.14 -I -B`) | Exit |
|---|---:|
| `scripts/t1440_recount.py results/t1440/blind` | 0 |
| `scripts/fold.py ~/Source/voynich-research > results/t1440/fold_rerun.md` (after the push) | 0 |
| `diff results/t1440/fold_rerun.md scripts/fold_result.md` | 0 |
| `scripts/t1440_reviewed.py results/t1440` | 0 |
| `scripts/t1440_toggles.py > results/t1440/toggles.csv` | 0 |
| `scripts/t1440_f3.py > results/t1440/f3.csv` | 0 |

The four `t1440` scripts were each run twice. `cmp` found every output identical.

`fold.py`'s output is byte-identical to the report.

Data:

* ZL3b: `dl/ivtff/ZL3b-n.txt`, identical to the copy `fold.py` reads.
* Macer: `~/Source/voynich-research` at 816e49d,
  `research/2026-11-18-opcheor-paralleles/latin/vers.tsv`.
