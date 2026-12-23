# T1647: does the build-up reset at each paragraph or run down the whole page?

Issue #1250. Verdict under [the plan](plan.md): **control-failed**.

The manuscript was not scored. No fit with a page variable was run on GC2a or IT2a, so the question stays
open. `planted_g`, the control for a habit that runs down the page, passed in 17 of 20 copies against a
bar of 18.

## Deciding values

| Value | Bar | Observed | Result |
|---|---|---|---|
| Forecast power for +.055 in c | at least .90 | .925 | passes |
| Forecast power for +.055 in g | at least .90 | .958 | passes |
| `planted_c` copies with b_c excluding 0 and b_g including 0 | at least 18 of 20 | 18 | passes |
| `planted_g` copies with b_g excluding 0 and b_c including 0 | at least 18 of 20 | 17 | **fails** |
| GC2a b_c and b_g | the decision rule | not computed | stopped |

The three failing `planted_g` copies ([control.md](control.md)):

| Copy | What failed | Slope | 95% interval |
|---:|---|---:|---|
| 1 | b_c misses 0 | +.0350 | +.0041 to +.0684 |
| 2 | b_c misses 0 | -.0336 | -.0608 to -.0057 |
| 18 | b_g reaches 0 | +.0330 | -.0003 to +.0657 |

![slopes recovered from the planted copies](control.svg)

## What the control does show

These are shuffled and planted copies, not the manuscript.

| Arm | Planted | Mean b_c | Mean b_g | b_c excludes 0 | b_g excludes 0 |
|---|---|---:|---:|---:|---:|
| `planted_c` | +.055 in c | +.0533 | -.0000 | 19 | 1 |
| `planted_g` | +.055 in g | -.0016 | +.0531 | 2 | 19 |
| `null` (not deciding) | none | +.0010 | -.0059 | 0 | 2 |

The fit recovers each planted slope and does not move it to the other variable. The miss is one of sharpness,
not of bias. It does not license scoring.

## Both readings of the control bar

The issue says each control must give both results "in at least 18 of 20". The plan read this per copy,
before the run.

| Reading | `planted_c` | `planted_g` | Control |
|---|---|---|---|
| Both in the same copy (the plan, decides) | 18 | 17 | fails |
| Each counted over the 20 copies apart | 19 and 19 | 19 and 18 | would pass |

The verdict stays `control-failed`. Nothing is rerun with other seeds or another reading.

## What the plan got wrong

**The precheck gate did not match the control bar.** The gate asks for 90% power per slope. The bar asks
for both results in the same copy, in 18 of 20. At the forecast power that is likely to fail by chance
([odds.md](odds.md)):

| Arm | Chance per copy | Chance of at least 18 of 20 |
|---|---:|---:|
| `planted_c` | .879 | .56 |
| `planted_g` | .910 | .73 |
| both | | .41 |

This could have been computed before the plan was pushed. It was not.

The forecast itself held up. b_g was detected in 19 of 20 copies against a forecast power of .958, and b_c
in 19 of 20 against .925.

## For a later task

The page-variable fit on the real text is still unseen. A new plan could size the control before fixing it:
more copies with a bar set as a share, or a larger plant. Either is a new rule, to be fixed by whoever
files that task.

## Commands

Python 3.14, standard library, `nice -n 10`, at most 2 processes.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1647.py check` | 0 |
| `python3.14 -B -s scripts/t1647.py power <dl>` | 0 |
| `python3.14 -B -s scripts/t1647.py control <dl>` | 0 |
| `bash scripts/t1647_repeat.sh <dl> <scratch>` | 0 |
| `python3.14 -B -s scripts/t1647_odds.py` | 0 |
| `python3.14 -B -s scripts/t1647_graph.py` | 0 |

`score` was not run. The repeat remade the precheck and the control under `PYTHONHASHSEED` 0 to 4. All four
files matched byte for byte in every seed, so the spread is zero ([repeat.log](repeat.log)).
