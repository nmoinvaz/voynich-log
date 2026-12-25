# T1801: a Gibbs decipherer for word-halves ciphers (issue #1409)

**Control-failed.** The positive control recovers .0160 of a one-to-one substitution against a bar of .95, so check 3 was not run and the decipherer is not ready for use. The joint it reports is correct; the search fails, because no move swaps the letters of two units.

A build task, so there is no verdict. No held-out cipher and no Voynich text was solved.

## Checks

| # | Check | Deciding value | Bar | Result |
|---:|---|---|---|---|
| 1 | Reported joint against an independent Python computation | largest relative difference 3.8e-14 over 7 states; decoded letters equal | <= 1e-6 | passed |
| 2 | Positive control: one-to-one substitution | seed 0 recovers .0160 (seeds 1, 2: .0000, 1.0000) | >= .95 | **failed** |
| 3 | Tune cipher, true splits given | not run, as the plan's stop rule requires | >= .90 | not run |

Not one of the issue's checks: `gibbs_t1801/tests/exact.rs` compares the sampler with an enumerated posterior. Total variation is .0033 (split prior .5) and .0028 (.2), limit .01. That toy posterior is flat. With 400 training letters instead of 40, the distance swung from .003 to .09 between seeds, which is the same poor mixing on a sharp posterior.

## Why check 2 failed

![Letters recovered against joint log-probability](t1801.svg)

- No restart improved on its best state after sweep 24 of 1,200.
- One restart of 12 (seed 2) found the key. Its joint, -73,986.3, is 32,813 nats above the next best state. The model prefers the key; the sampler rarely reaches it.

After the failure, `stuck` tried every one-letter change and every two-unit swap on each seed's kept state, scored by the Python joint. It was not planned and decides nothing.

| Seed | Letters recovered | Distinct letters in the key (of 23) | One-letter changes that raise the joint | Swaps that raise the joint | Best swap (nats) |
|---:|---:|---:|---:|---:|---:|
| 0 | .0160 | 18 | 0 of 506 | 7 of 248 | +649.3 |
| 1 | .0000 | 14 | 0 of 506 | 5 of 241 | +349.6 |
| 2 | 1.0000 | 23 | 0 of 506 | 0 of 253 | -707.2 |

The two wrong states are local maxima for the unit move. Some swaps improve them, but one-letter moves can only make a swap by first lowering the joint.

## What the plan got wrong

**The schedule was chosen on a cipher unlike the control.** The development cipher has 469 units, about 73 letters each. The control has 23 units, about 1,496 letters each. All four grid cells tied at the same best joint ([dev.md](dev.md)), so the rule took the cheapest: T0 5, 1,000 annealing sweeps. A higher T0 or a longer schedule was not tried on the control.

**Both readings of check 2.** As planned, seed 0 decides: failed. Keeping the highest joint over all 12 restarts would give the key, 1.0000. That rule was not planned and is not claimed.

## Diagnostic, decides nothing

The tune cipher with blind splits after 100 sweeps at T0 10, one restart:

| Letters recovered | Words split as the cipher did | Joint | Seconds per sweep |
|---:|---:|---:|---:|
| .2362 | .8063 | -181,269.4 | .049 |

The time is from a shared machine. It puts a 1,200-sweep blind restart near a minute.

## Commands

| Command | Exit |
|---|---:|
| `cargo test --release` in `gibbs_t1801/` (log/test.log) | 0 |
| `scripts/t1801_run.sh check1pre` | 0 |
| `scripts/t1801_run.sh check1` (4 states, then 7) | 0, 0 |
| `scripts/t1801_run.sh dev` | 0 |
| `scripts/t1801_run.sh check2` | 3 (bar not met) |
| `scripts/t1801_run.sh stuck` | 0 |
| `scripts/t1801_repeat.sh` | 0 |
| `scripts/t1801_hashseeds.sh` | 0 |
| `python3.14 -B scripts/t1801_graph.py` | 0 |

The repeat runs every solving and scoring phase again and compares 13 output files. All 13 are byte-identical. The problem files are identical under `PYTHONHASHSEED` 0 to 4.

## Files

```
gibbs_t1801/        the sampler (std only); tests/exact.rs
scripts/t1801_*     driver, independent joint, run scripts, graph
results/t1801/
  plan.md  dev.md  dev.json  problems.json  t1801.svg
  check1.json  check2.jsonl  stuck.json  blind.json
  states/           the state each joint check read
  log/              stderr and stdout per phase, exit codes
```

## Round 2

**Checks 1, 2 and 3 pass.** With a two-unit swap move and the highest joint of 12 restarts, the decipherer recovers 1.0000 of the one-to-one substitution and .9971 of the tune cipher with true splits given. Plan: [round2.md](round2.md), pushed before the runs. Bars are unchanged. Everything above this heading is round 1 as it was.

| # | Check | Deciding value | Bar | Result |
|---:|---|---|---|---|
| 1 | Reported joint against the independent Python computation | largest relative difference 3.0e-14 over 10 states; decoded letters equal | <= 1e-6 | passed |
| 2 | Positive control: one-to-one substitution | 1.0000 (seed 3, restart 0; joint -73,986.3, the truth's) | >= .95 | passed |
| 3 | Tune cipher, true splits given | .9971 (seed 3, restart 2; joint -125,571.5, truth -125,640.7) | >= .90 | passed |

### Restarts

![Letters recovered against the joint of every round 2 restart](round2/t1801_round2.svg)

The result is one restart of 12. Each seed's best is shown beside it and decides nothing.

| Problem | Seed 3 | Seed 4 | Seed 5 | Restarts that read it | Seconds per restart |
|---|---:|---:|---:|---:|---:|
| Check 2 | 1.0000 | 1.0000 | .0160 | 4 of 12 | 42 to 48 |
| Check 3 | .9971 | .9971 | .0092 | 8 of 12 | 71 to 92 |
| Blind | .1146 | .0246 | .9078 | 1 of 12 | 180 to 208 |

- The swap move does not end the trapping. Most restarts of check 2 and the blind run still finish in a wrong key.
- Seed 5 alone would have failed checks 2 and 3.
- A successful restart stands at least 25,784 nats above every failed one. When all restarts fail, nothing in the output says so.
- One success in 12 does not say how often 12 blind restarts will find the reading.

### Blind diagnostic, no bar

The tune cipher with blind splits, at the full schedule.

| State | Letters recovered | Words split as the cipher did | Units in use | Joint |
|---|---:|---:|---:|---:|
| Result (seed 5, restart 0) | .9078 | .9568 | 1,014 | -159,074.0 |
| Reference from the truth, as built | .8963 | .9600 | 1,373 | -174,604.9 |
| Reference after argmax sweeps | .9028 | .9581 | 1,114 | -160,457.2 |

The result is 1,383 nats above the reference. So the search did not fall short of the truth here; the model prefers its own reading. Check 3 shows the same on a smaller scale: the result is 69 nats above the truth state, which reads .9995.

This is our own tune cipher. No held-out cipher and no Voynich text was solved.

### What round 2 got wrong

The driver's truth reference passed every true letter through the score's normalization, which folds v into u. The alphabet keeps them apart. The first `check2.json` therefore gave a truth joint of -78,929.9; the right value is -73,986.3. No other value used it: the 12 check 2 rows are byte-identical after the fix, and the check passes either way. Both versions are in the history.

### Commands

| Command | Exit |
|---|---:|
| `cargo test --release` in `gibbs_t1801/`, swaps off and on (round2/log/test.log) | 0 |
| `scripts/t1801_repeat.sh`, round 1 replayed with swaps off: 13 files byte-identical | 0 |
| `scripts/t1801_run.sh r2check2 results/t1801/round2` (before and after the fix) | 0, 0 |
| `scripts/t1801_round2.sh` (r2check3, r2blind, check1) | 0 |
| `scripts/t1801_round2.sh repeat`: 17 files byte-identical | 0 |
| `python3.14 -B scripts/t1801_graph.py` | 0 |

The exact-posterior test with swaps gives total variation .0022 (split prior .5) and .0007 (.2), limit .01.
