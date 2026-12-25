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
