# T1821 part B: gate dry run and forecast (issue #1429)

**Supported** (under [plan.md](plan.md)): the true key and the 90% keys of all three seeds beat the best decoy by .15.
The forecast is [../../t1821_forecast.md](../../t1821_forecast.md). This is a verdict about the gate's reach. No
manuscript text was read.

## Controls, run before the values they guard

| Id | Check | Value | Bar | Result |
|---|---|---|---|---|
| P1 | Timm jar rebuilds the shipped text | identical | identical | pass |
| P2a | True key reads the tune cipher | .9995 of letters | at least .999 | pass |
| P2b | Tune plaintext share against the Romans passage | .9286 and .9291 | differ by at most .05 | pass |
| P3 | Solver replays T1801 blind seed 5 restart 0 | byte-identical | byte-identical | pass |
| N1 | Tune plaintext with letters shuffled | .147 against .929 | lower by more than .05 | pass |

The control values are from this task's own scorer, before the switch to T1820's.

## Deciding values

| Value | Result | Bar |
|---|---:|---:|
| Best decoy's lexicon share | .282 | |
| True key's margin over it | +.644 | at least .15 |
| 90% keys' margin, weakest seed | +.240 | at least .15 |
| 80% keys' margin, weakest seed | +.063 | at least .15 |
| Lowest accuracy the screen catches | 90% | |
| Confirmation r, held share over fit share | .996 | at least .8 |
| 90% keys' confirmation margin, weakest seed | +.238 | at least .15 |
| Lowest accuracy the confirmation catches | 90% | |

![Lexicon share against letters read right](shares.svg)

## Reproducibility

* Each of the 6 kept decoy restarts, solved a second time, is byte-identical (`../decoy/repeat.json`). The other 42
  restarts were solved once.
* Under `PYTHONHASHSEED` 0 to 4 the degraded keys, decoy rows, problem hashes, kept states, `summary.json` and the graph
  are identical (`log/hashseeds.log`). The graph was redrawn afterwards to move its labels; its values did not change.

## Commands

Run from the worktree. `W` is a scratch folder outside the repo.

| Command | What it does | Exit |
|---|---|---:|
| `scripts/t1821_b_run.sh W build` | builds `gibbs_t1801` | 0 |
| `scripts/t1821_b_run.sh W controls` | P1, P2, N1, P3 | 0 |
| `scripts/t1821_b_run.sh W degrade` | degraded keys, own scorer, then T1820's | 0, 0 |
| `scripts/t1821_b_run.sh W solve` | 48 decoy restarts | 1, 1, 0 |
| `scripts/t1821_b_timm.sh W` | rerun at 2,700 lines | 0 |
| `scripts/t1821_b_run.sh W report` | decoy rows and kept states | 0 |
| `python3.14 -B -s scripts/t1821_b_forecast.py` | summary and graph | 0 |
| `scripts/t1821_b_repeat.sh W` | repeat and hash seeds | 0 |

A restart took 162 to 829 s on a loaded Mac (median 252 s), 4.3 CPU-slot hours in all.

## What the plan got wrong

1. **Timm's length.** 2,400 lines hold fewer than 23,000 words. Both exits 1 of `solve` are this assertion, the second a
   run made to read the error. No restart had started. It was amended to 2,700 lines.
2. **Part A's output.** The plan read r from `transfer.json`, which holds letter accuracy only (ratio 1.001). r is the
   lexicon share ratio, computed here from part A's pushed fit state and held-out letters (e771794b).
3. **The scorer.** T1820's landed after the degraded keys were scored. The rerun under it gave identical values.
4. **T1810's margin** was to stay an input still to come. It was pushed meanwhile (-.191, 55751638) and is in rule (2).
