# T906 · Independent recount of T890's first-line p/f pairs

**Verdict: supported.** Recounted from `results/t890/plan.md` and `README.md` with own code, T890's
decisive numbers reproduce once the unstated steps are read from its code. All 205 comparisons
pass. The step that matters most is how a comment before `<%>` is read (8 ZL lines).

[plan](plan.md) · [checks](checks.csv) · [controls](controls.csv) · [unstated steps](unstated.md) ·
[`scripts/t906_recount.py`](../../scripts/t906_recount.py)

## Decisive numbers

Counts exact. Expected, sd, O/E, p and upper bound equal to 3 significant figures (or to the
decimals T890 prints).

| Reading | Mark | Lines | Pairs | Expected (T890 / T906) | p (T890 / T906) | Result |
|---|---|---|---|---|---|---|
| ZL | p/f | 516 | 291 | 259.95 / 259.951 | .001743 / .001743 | pass |
| IT2a | p/f | 523 | 302 | 266.41 / 266.407 | .000410 / .000410 | pass |
| ZL | t | 533 | 241 | 208.87 / 208.872 | .000751 / .000751 | pass |
| IT2a | t | 550 | 257 | 217.44 / 217.439 | .000056 / .0000561 | pass |
| ZL | k | 546 | 407 | 388.77 / 388.767 | .0727 / .0727 | pass |
| IT2a | k | 553 | 428 | 406.96 / 406.965 | .0481 / .0481 | pass |

Also reproduced: commas joined (4 rows), pairs by separator (6 rows), fifth counts and fitted
weights (30 rows), margins, first-line counts (736, 772), file sha256, and the verdict `undecided`
from the plan's table. Largest relative miss: expected 1.5e-5, p 1e-3.

## Controls (run first)

All pass. See `controls.csv`.

* Pair distribution, inclusion and pair inclusion against brute-force enumeration on 200 random
  lines of up to 9 slots: error under 1e-15.
* Fit: expected marked count per fifth matches the observed one to 1e-13.
* Convolution: mean and variance equal the sums over lines; mass is 1.
* Monte Carlo (20,000 draws, ZL p/f): p .0022 (se .0003) against exact .00174. The call does not
  depend on draws. Every expectation and p here is exact.

## What the plan left open

12 steps, listed in [unstated.md](unstated.md) with the code line that fixes each. None changes the
verdict. The first-pass literal reading (comment before `<%>` blocks the line) gave ZL 728 first
lines, 288 pairs, E 256.59 and p .0015, which is how the first mismatch was found.

## Not covered

* The gate (200 synthetic books per case) was not rerun. The task named the statistic, not the gate.
* T890's claim that two readings drawn independently never pass alone, the outside figure
  (about twice a raw rate) and "byte-identical reruns" were not checked.
* The comparison rule was refined after the first run: three differences were print precision in
  T890's files (6 decimals for p, 4 for weights). The refinement is post-hoc.

## Files

| File | Content |
|---|---|
| `plan.md` | written before any count |
| `controls.csv` | control outputs |
| `checks.csv` | 205 comparisons, all pass |
| `unstated.md` | unstated steps table |
| `recount_alta_fros0_strict0_sub00.csv` | main recount (T890's convention) |
| `recount_altb_*`, `*_fros1_*`, `*_strict1_*`, `*_sub01.csv` | variants for the unstated steps |

    cd ~/v/vr && nice -n 10 python3 -I -B -u scripts/t906_controls.py DL/ivtff OUT
    scripts/t906_recount.py DL/ivtff OUT [alt=b] [fros=1] [strict=1] [sub0=1]
    scripts/t906_compare.py DL/ivtff results/t890 OUT
