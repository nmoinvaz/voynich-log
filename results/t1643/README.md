# T1643: with the word held fixed, does the vowel after ch and sh still switch from page to page?

**Verdict: control-failed.** The test is too weak to see the planted switch. In GC2a only 19.1% of
planted copies passed the permutation null's 99th percentile, so 18 of 20 was out of reach. The run
stopped at the power precheck, as the plan set. No page share of a twin form was computed, and the
question stays open.

## Deciding values

| Value | GC2a (decides) | ZL3b (exploratory) | Bar | Met |
|---|---:|---:|---|---|
| Planted .15 switch, share of 2,000 copies above the null's 99th percentile | .191 | .165 | at least .5 to run the draws | no |
| Positive control, draws with p < .01 of 20 | not run | not run | at least 18 | |
| Negative control, draws with p < .01 of 20 | not run | not run | at most 1 | |
| p of the manuscript's ratio | not computed | not computed | < .01 supported, > .05 refuted | |

At .191 per copy, the chance of 18 or more passes in 20 is under 1e-10.

## Precheck

| Value | GC2a | ZL3b |
|---|---:|---:|
| Eligible pages (10 or more twin tokens) | 110 | 107 |
| Pages in a cell with degrees of freedom | 105 | 102 |
| Twin tokens in those cells | 1849 | 1679 |
| Cells (twin group in stratum) | 53 | 42 |
| Degrees of freedom | 567 | 504 |
| Null 99th percentile of chi-square / df | 1.195 | 1.193 |
| Median planted chi-square / df | 1.139 | 1.128 |

## Why it is weak

* A scored GC2a page holds about 18 twin tokens, spread over several twin groups.
* The statistic has one degree of freedom for about every 3.3 tokens. A per-page switch moves all
  groups on a page together, but the statistic tests each group's table alone and adds them up.
* Four of the 12 GC2a groups have no e form, so the planted e share cannot move their tokens.

The last point is the plan's choice. The issue fixes the size of the plant in the e share only.

## Twins (`twins.json`)

Listed from type counts alone and committed first. A slot is shown as `_`.

| Group | GC2a forms (tokens) | ZL3b forms (tokens) |
|---|---|---|
| `ch_dy` | e 544, o 88 | e 493, o 87 |
| `sh_dy` | e 450, o 52 | e 424, o 53 |
| `ch_l` | o 388, a 55 | o 378, a 46 |
| `ch_r` | o 221, a 77 | o 208, a 76 |
| `ch_` | o 109, y 174 | o 72, y 147 |
| `sh_` | e 31, o 134, y 90 | e 24, o 118, y 94 |
| `sh_r` | o 94, a 36 | o 95, a 30 |
| `ch_ky` | e 59, o 34 | e 59, o 35 |
| `ch_ckhy` | e 47, o 20 | |
| `ch_s` | e 32, o 35 | e 32, o 37 |
| `ch_daiin` | e 23, o 42 | e 33, o 45 |
| `ch_ty` | e 23, o 35 | e 20, o 36 |

## Where the task or the plan was wrong

* The issue's plant of .15 cannot reach its own 18 of 20 bar with this statistic and these counts.
* The issue says a page's topic cannot favor one twin. That holds only if the twins are one word
  spelled two ways, which is not established.
* The issue's positive control is 20 draws. The plan stops before them when the precheck is under
  .5, so none was drawn. There is one reading of the verdict either way.
* The plan's command list includes the control, score and repeat runs. None ran.
  `t1643_score.py`, `t1643_run.sh` and `t1643_repeat.sh` are committed but have never been run.
  `t1643_repeat_pre.sh` was added after the plan to repeat what did run.

## For a redesign

No page share of a twin form has been written or scored, so GC2a can still decide a new rule. One
with a single degree of freedom per page, pooling a page's e excess over all its twin groups,
would likely have more power against a per-page switch. That has not been computed.

No graph: the stop left only the summaries above.

## Commands

From the repository root. `DL` is `~/Source/voynich-log/dl`, `<scratch>` any empty folder. All runs
used `nice -n 10`, one process.

| Command | Commit holding its output | Exit |
|---|---|---:|
| `python3.14 -B -s scripts/t1643_twins.py DL results/t1643/twins.json` | 847f6716 | 0 |
| `python3.14 -B -s scripts/t1643_lib.py` (self-test) | | 0 |
| `python3.14 -B -s scripts/t1643_power.py DL results/t1643/power.json` | 14f85466 | 0 |
| `sh scripts/t1643_repeat_pre.sh DL results/t1643 <scratch>` (hash seed 1, `cmp` of 2 files) | this one | 0 |

`twins.json` and `power.json` are byte-identical on the second run. No value depends on set order.

## Files

* `plan.md`: the rule, committed and pushed before the precheck (c1a5ef5a).
* `twins.json`: the twin list.
* `power.json`: the precheck. It holds summaries only.
