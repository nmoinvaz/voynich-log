# T1812 plan (issue #1420): success rate per blind restart

Build task, no verdict on the manuscript. Written and pushed before any run.

## Data and units

- T580 tune cipher, `results/t587/t580_B_units.jsonl`, with blind splits, built by `t1801_run.blind_problem` (Bible Latin letter model).
- No benchmark target, no held-out cipher, no manuscript text. Nothing under `dl/t1806_bench/sealed/` is opened.
- Code: `gibbs_t1812/`, a copy of `gibbs_t1801/` at main, with two options that are off by default.

## Variants

All use round 2's settings: 10 swap proposals per unit in use per sweep, up to 50 argmax sweeps from the best state.

| Variant | Start | Schedule |
|---|---|---|
| base | random | T0 5, 1,000 annealing sweeps, 200 sweeps at temperature 1 |
| start | frequency matched | as base |
| exchange | random, one per replica | 4 replicas at temperatures 5^(k/3): 1, 1.710, 2.924, 5; N sweeps each, no annealing |

Choices the issue leaves open:

- **Frequency-matched start.** Splits are drawn as in the random start. Units in use are ranked by their count of written tokens, ties in a seeded random order. There are about 1,000 units and 23 letters, so "units ranked by count take letters ranked by unigram frequency" needs a many-to-one rule. In rank order, each unit takes the letter whose share of its role's tokens is furthest below that letter's unigram frequency (ties: the more frequent letter). The first units of a role therefore take the letters in frequency order.
- **Exchange.** After every sweep of all replicas, neighbor rungs are offered an exchange, pairs (0,1),(2,3) after odd sweeps and (1,2) after even ones, accepted with probability `min(1, exp((J_hot - J_cold)(1/T_cold - 1/T_hot)))`. The best state of any replica is kept.
- **CPU matching.** Calibration on seed 99, restarts 0 and 1, base and exchange with N = 300, two processes at a time. N = 300 x (mean base CPU) / (mean exchange CPU), rounded to the nearest 10, and written to `results/t1812/calibration.json` before any scored run. Calibration runs are not scored. Exit state and letters of calibration runs are discarded.

## Seeds and runs

- Seeds 6 to 11, restarts 0 to 3: 24 restarts per variant. Restart seed `restart_seed("blind", seed, restart)`, the same for each variant. Seeds 3 to 5 (round 2) are not reused, since their one success is known.
- At most 2 processes at nice 10. Jobs are ordered by (seed, restart, variant), so the variants share the machine's load.
- CPU seconds: user plus system time of the solver process. The Python driver is not counted.

## Controls, before any scored restart

| Control | Bar |
|---|---|
| Positive 1: `tests/exact.rs`, plain and swap sampler against the enumerated posterior | total variation < .01 |
| Positive 2: the same test with exchange, 3 rungs 1 to 3, every rung against its tempered posterior | total variation < .01 |
| Negative for test 2: exchange that always accepts | total variation of the cold rung >= .01 |
| Replay: both options off, round 2 blind seed 5 restart 0 | report byte-identical to `results/t1801/round2/states/blind_seed5.txt` |

A failure stops the task as control-failed. One more negative is read with the scored runs: the start state of every restart, before any sweep, must read below .5.

## Statistics

Per restart: letters recovered, split match, joint, CPU seconds. Per variant: restarts, share reading at least .5, successes per CPU hour, best joint, best letters recovered, mean CPU seconds, and exchange acceptance.

## Decision rule and abstaining

- An option is called better than base only if its successes per CPU hour are higher and a one-sided Fisher exact test on successes out of 24 gives p < .05.
- Otherwise the comparison is reported as undecided. At round 2's base rate of 1 in 12 this needs about 8 successes against 2, so only a large gain can show.
- If exchange's total CPU differs from base's by more than 20%, "matched CPU time" is not claimed; the per-CPU-hour figures stand, since they use measured time.
- All deterministic outputs are produced twice and compared byte for byte. CPU seconds are kept from the first run, in a separate file.
