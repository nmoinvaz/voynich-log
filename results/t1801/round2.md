# T1801 round 2 plan (issue #1409)

Round 1 was control-failed: its sampler had no swap move ([README.md](README.md)). This file is written and pushed before any round 2 run.

## Changes from [plan.md](plan.md)

| # | Change |
|---:|---|
| 1 | A two-unit swap move beside the one-unit move |
| 2 | The result is the state with the highest joint over all 12 restarts, not seed 0's best |
| 3 | Fresh solver seeds 3, 4 and 5, four restarts each. Restart seeds are derived as before |

Everything else is as in round 1: data, model, the other moves, starts, T0 5, 1,000 annealing sweeps, 200 sweeps at temperature 1, up to 50 argmax sweeps. The schedule is not chosen again.

## Swap move

- Two different units in use are drawn uniformly. The proposal exchanges their letters.
- It is accepted with probability `min(1, exp(change in joint / T))`. At T 0, only a rise above 1e-9 is accepted. Units with the same letter make no move.
- A sweep is the unit moves, then 10 swap proposals per unit in use, then the split moves.
- The argmax sweeps use the same moves, so they stop after a sweep in which none of these changed the state.

## Checks

| # | Check | Bar |
|---:|---|---|
| 1 | Reported joint against the independent Python computation, on every round 2 state | <= 1e-6 |
| 2 | One-to-one substitution: letters recovered by the result | >= .95 |
| 3 | Tune cipher, true splits given: letters recovered by the result. Run only if check 2 passes | >= .90 |

Each seed's best state is reported beside the result and decides nothing.

Before the checks, `tests/exact.rs` must also pass with the swap move on (total variation < .01). A failure there is a bug: stop. Round 1 must replay byte for byte with the swap move off. All round 2 outputs are run twice and compared.

## Diagnostics, no bar

- **Blind, full budget.** The tune cipher with blind splits under the same schedule, seeds and result rule. It runs whether or not check 2 passes. Reported: letters recovered, share of words split as the cipher did, joint, time.
- **Blind reference from the truth.** Each word type takes its most common true split, or stays whole where no true split fits two parts. Each unit takes its most common true letter. Its joint is reported as built and again after argmax sweeps from it. A reference above the blind result means the search missed it; a result above the reference means the model prefers a wrong reading.
- **Truth joint** of the check 2 and check 3 problems, beside their results.

Outputs go to `results/t1801/round2/`.
