# T1653: do the free e-run and i-run lengths, pooled, drift along the line?

**Verdict: refuted.** In GC2a the pooled D of the 21 twins is +.0065 with two-sided p .374, above the .05
bar. A planted drift of +.035 passed in 20 of 20 copies. This does not exclude a smaller drift. Rule and
choices: [plan.md](plan.md).

![Observed pooled D and planted copies against the shuffle null](score.svg)

## Deciding values

GC2a, all paragraph lines. D is longer minus shorter rightwardness within twins.

| Value | Result | Bar | Met |
|---|---:|---:|---|
| Forecast: share of +.035 copies passing p below .01 | .9847 | .97 or more | yes |
| Control: planted copies passing, of 20 | 20 | 18 or more | yes |
| Pooled D | +.0065 | none | |
| Pooled p, for supported | .3745 | below .01 | no |
| Pooled p, for refuted | .3745 | above .05 | yes |

## Each class (not deciding)

| Class | Twins | Longer | Shorter | D | p | Sign: further right |
|---|---:|---:|---:|---:|---:|---|
| e | 12 | .4818 | .4839 | -.0011 | .916 | shorter run |
| i | 9 | .5231 | .5172 | +.0150 | .170 | longer run |

Neither sign stands out from its null.

## Pooled D by Currier language (not deciding)

| Language | Twins | D | p |
|---|---:|---:|---:|
| A | 16 | +.0373 | .122 |
| B | 21 | +.0039 | .616 |
| unmarked | 7 | +.0141 | .860 |

The A null is about three times as wide as that of all lines, so A's larger D says little.

IT2a, exploratory with no control, gives pooled D -.0002, p .978. All other values are in
[score.md](score.md).

## Control

20 shuffled copies with +.035 planted in every twin of both classes. Their pooled D has mean +.0349, SD
.0071, range +.0195 to +.0465. The largest p is .0083 ([control.md](control.md)).

## What the plan got wrong

**Its calibration did not work for one twin.** The plan sets all move probabilities at once. `aiiin` sits
two steps up a chain (`ain`, `aiin`, `aiiin`), and its bracket closed while `aiin` was still moving. It was
planted at +.093, not +.035 ([control_first.md](control_first.md)). `scripts/t1653_control.py` sets `aiiin`
after the others, and every twin then calibrates within .001 of +.035. Both runs were made before any
observed D.

| Reading | Planted passes | Mean pooled D of copies | Gate |
|---|---:|---:|---|
| Every twin at +.035, as the plan states (deciding) | 20 of 20 | +.0349 | met |
| The plan's all-at-once bisection (`aiiin` at +.093) | 20 of 20 | +.0406 | met |

The verdict is the same under both.

**It expected planted copies to spread wider than the null.** Their SD is .0071 against the null's .0073.

## Scope

- The 20 copies share one set of move probabilities. A single twin's mean over them ranges from +.023 to
  +.049, which is sampling on few tokens.
- The length-stratified pooled difference is -.0078, of the other sign than D. No p was computed for it.
- Twins are weighted by tokens. `aiin` counts in two twins.

## Commands

From the repository root, `nice -n 10`, one process, Python 3.14 standard library. `<dl>` is the download
folder.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1653.py check` | 0 |
| `bash scripts/t1653_run.sh forecast <dl> <scratch> 1` | 0 |
| `bash scripts/t1653_run.sh control <dl> <scratch> 1` (first control, kept as `control_first`) | 0 |
| `python3.14 -I -B scripts/t1653_control.py check` | 0 |
| `bash scripts/t1653_control_run.sh <dl> <scratch> 1` | 0 |
| `bash scripts/t1653_run.sh score <dl> <scratch> 0 1 2 3 4` (stopped during seed 1) | 143 |
| `bash scripts/t1653_seeds.sh <dl> <scratch> 1 2 3 4` | 0 |
| `python3.14 -B -s scripts/t1653_graph.py` | 0 |

The first score command made the score under seed 0 twice, byte for byte the same. Its seed 1 run then got
a SIGTERM from outside the script, while the machine's load was above 300. The sender is not known.
`t1653_seeds.sh` ran seeds 1 to 4 again with unchanged inputs, and all four match `score.json` and
`score.md`. Forecast and both controls match between seeds 0 and 1. The graph was made twice and matches.
