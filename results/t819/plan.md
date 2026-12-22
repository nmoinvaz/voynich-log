# T819 plan: do fixed-size plant gates overstate the power behind four refutations?

Written before any run. Audit only: the gates are rerun, no manuscript statistic is scored beyond what each gate computes. findings.csv is not edited. No solver, no decoding.

## Question

F732 (T653), F757 (T661), F763 (T679) and F857 (T765) were gated with a plant of fixed total. T743 showed a fixed plant can detect always where a binomial plant of the same expected size detects 62 to 64% (F825). Does each of the four still pass its own bar when the planted count is drawn per draw from a binomial?

## What would favor, what would refute

* Favors "the refutation is backed": the binomial gate meets the producer's own bar in every reading the finding used.
* Refutes it (flag): in any reading the binomial detection falls under the producer's bar.
* Strongest alternative: the fixed gates are already far from the detection edge, so the binomial's spread (SD about 5 to 10% of the plant) cannot move detection. This predicts equal rates in both forms. A binomial rate near the fixed rate is the outcome that favors it.
* Both outcomes are possible. Each bar sits at a point where a lower plant would miss, so the test can fail.

## Rule (from the task, fixed)

Seed `Random(819)`. For each producer, rerun its gate function unedited, except that the planted count is drawn per draw from a binomial with the original plant's expected size. Keep the original number of draws and the original detection bar, in each reading the finding used. Report detection out of draws beside the original fixed-plant rate. Backed if the binomial detection meets the original bar in every reading, else flag.

A 20-draw gate that needs 20 of 20 can miss by chance alone even when each draw detects 98%. So each row also carries an exact or larger-sample per-draw detection rate. That column is exploratory and does not change the verdict.

## Binomial plant per producer

All binomials are drawn with the producer's own rng object, which the wrapper seeds with 819. n is the universe the original plant selected from. p is fixed so n·p equals the original plant's size.

| Task | Gate function (unedited) | Original plant | Binomial plant | Readings | Bar |
|---|---|---|---|---|---|
| T653 F732 | `t653_agreement.controls` | `rng.sample(universe, (n+10)//20)`: 5% of eligible openings, nearest integer | k ~ Bin(n, (n+10)//20 / n), then `rng.sample(universe, k)` | ZL3b (the control runs on ZL self-aligned) | 20 of 20 opening-only trials with gap at or under -4 points; at least 18 of 20 all-position trials under 2 points |
| T661 F757 | `t661_runs.calibrate` | triple total set to mean + 26 (nearest attainable at or below) | goal ~ Bin(N, target/N), N = triple windows in the reading; planted at the largest attainable total at or under the goal; a goal above the support is a miss; a goal under the support leaves a null draw | ZL3b, IT2a, GC2a | at least 18 of 20 planted at p under .01, at most 1 of 20 false, effect at least 3 SDs |
| T679 F763 | `t679_pairs.controls` | `rng.sample(d.edges, (3·size+2)//5)`: 60% of eligible edges | k ~ Bin(size, target/size), then `rng.sample(d.edges, k)` | ZL3b, IT2a, GC2a | formula called in at least 18 of 20, at most 1 of 20 clean called formula |
| T765 F857 | `t765_len.gate_section` | add .05 of correlation by upward swaps | K swaps ~ Bin(movable, m/movable), m = mean accepted swaps of the original plant (200 calibration plants, Random(819)); same swap proposal and acceptance as `Test.plant` | ZL3b and IT2a, A and B | ZL3b detects at least 16 of 20 in both A and B (IT2a beside, no bar) |

T679's single 20% plant is not gated (the plan says "calls without gating"), so it stays as in the producer. T653's all-position control is a no-effect check; it is run with the same binomial intercept and reported.

## Wrapper

`scripts/t819_gate.py` imports each producer, replaces nothing but the count at the point where the plant is drawn, and calls the producer's own gate function. Three of the four hooks are an `rng` subclass whose `sample` (T653, T679) or a wrapper of module-level `plant` (T661) redraws the count. T765 needs one reimplemented step: `Test.plant` stops on a correlation goal, not on a count, so the wrapper runs the same proposal and acceptance loop for K accepted swaps. That is the only copied code. Every seed is recorded in the output CSV.

Temporary directories the producers open inside `results/t637`, `results/t661` and similar are redirected to `results/t819/tmp`.

## Controls (kept even if they fail)

1. Wrapper in fixed mode (count unchanged) must reproduce the producer's logged gate numbers: T653 20/20 and 20/20 (control table min/max), T661 20/20 per reading and 0 false, T679 formula 20/20 or as logged, T765 20/20 A and 19/20 B ZL3b. If a fixed-mode rerun differs, report that before any binomial row.
2. Fixed mode with the producer's own seed is compared with the stored tables (`results/t653/tables.md`, `results/t661/tables.md`, `results/t679/tables.md`, `results/t765/gate_*.json`).
3. A deliberately weak binomial (mean at 30% of the plant) must fail the bar. If it passes, the gate cannot see the plant and the row is control-failed.

## Timing

Time one draw of each gate first. If any full gate would run over 20 minutes here, stop, report the timing and do not run it. Run at most 4 processes under `nice -n 10`.

## Exploratory (labelled, not in the rule)

* Per-draw binomial detection from 200 draws (or the exact tail for T653, from the binomial law of the count).
* T765: detection if the effect itself varies, from the stored null SD and needed margin (T803's 88% note).
