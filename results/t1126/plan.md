# T1126 plan: independent recount of T442 part f (T439e on GC2a)

Written before any count. Nothing is committed (no credentials); the order is fixed by the files in this folder
and by `stage1.sha256`, which hashes the stage 1 outputs before any reviewed script is opened.

Archive state: `git log -1 --format=%h -- solver` = a3fb09d (the checkout's base; the solver is not used here and
`VOYNICH_APPROX` is unset). Checkout HEAD a3fb09d. Data: `dl/ivtff/GC2a-n.txt`, `ZL3b-n.txt`, `IT2a-n.txt`
(sha256 in T442's `sources.md`; re-verified in `checks.csv`).

## Hypothesis

T442 part f (`results/t442/t442f_GC.md`, `summary.md` row T439e) follows from its stated rule when recomputed by a
runner who did not write T442 or T439. Published values to reproduce:

| Quantity | Published | Kind |
|---|---|---|
| held-out B paragraphs, GC2a | 148 on 57 pages | exact |
| of them already scored in ZL | 131 (97 T439b set + 34 T439e set; 17 in neither) | exact |
| Voynich share in [.4, .7) | .534 | exact |
| own-word pour share on the same paragraphs | .316 | draw-based (pour shuffles) |
| H = share - pour share | +.218 | exact to 3 decimals if the pour is replaced by its exact mean; else draw-based |
| H 95% interval | +.126 to +.308 (1,000 page bootstraps) | draw-based |
| planted bar (plan plant) | H_plan +.086 (+.062 to +.110), 734 plant paragraphs | draw-based |
| second pour (null) | -.007 (-.035 to +.024) | draw-based |

## Rule (fixed before running; from the task)

* supported: every exact value matches and every draw-based value falls within 3 Monte Carlo standard errors of
  the published value under my own seed.
* refuted: one fails under the reviewed code's convention for unstated steps, with a concrete case.
* undecided: a check cannot run.
* Exact: 148, 131, H to 3 decimals. The share .534 and the pour share are reported as support.
* "Within 3 MC SE": for the interval ends and the plant bar, the SE is the standard deviation of that statistic
  over my own independent replicate runs (>= 10 replicate seeds, each a full 1,000-bootstrap / plant run), so the
  published value is compared as |published - my mean| <= 3 * SD. Which values depend on draws is listed in README.

## What favors it over the strongest alternative

The strongest alternative is that T442's numbers depend on a convention the plan does not state, so that a
reader following only the plan gets different counts. Favoring "supported": the blind recount (stage 1, built only
from the published text) and the convention recount (stage 2, after reading the reviewed code) agree with the
published numbers. Favoring the alternative: stage 1 and stage 2 differ, or stage 2 differs from the published
values.

## What would refute it

* Not 148 held-out paragraphs, or not 131 shared with ZL, under the reviewed convention.
* H differing from +.218 at the third decimal when the pour mean is exact and the Voynich share is exact.
* A draw-based value more than 3 SE from the published one under the recounter's seed.

## Method

Python standard library only. Scripts `scripts/t1126_*.py`; outputs in `results/t1126/`.

Stage 1 (blind, from the published text only; no T439/T442 script opened or imported):
1. Parse GC2a-n, ZL3b-n and IT2a-n IVTFF files. Paragraph = lines from a `<%>` to a `<$>` within one page.
   B = page `$L=B`. Fill = last-line width over the mean width of the paragraph's other lines (T439b2 text).
   Width and "uncertain reading" are not stated in the published text; stage 1 reports several readings of each and
   labels them as the blind guess.
2. Hash stage 1 outputs into `stage1.sha256`.

Stage 2 (convention, after stage 1 is hashed):
3. Read the reviewed scripts (`t439e_half_line_holdout.py`, `t442f_t439e.py`, `t442_load.py`, `t442_ivtff.py`) for
   the unstated steps. List each in the unstated-steps table of README.
4. Recompute the exact counts and H under the reviewed convention with my own code. Own-word pour: exact mean over
   all pours where the rule allows, plus Monte Carlo under my seed.
5. Controls first: plan plant (bar) must exclude 0 and second pour must include 0, on GC, as the reviewed plan
   requires; failure stops scoring.

Unstated steps are plan defects to report, not failing checks. Anything chosen after seeing results is labeled
exploratory. Two runs of every script must be byte-identical (fixed seeds, `PYTHONHASHSEED`-independent).
