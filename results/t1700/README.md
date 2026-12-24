# T1700: does an independent recount reproduce T1680's test of the three page leans together?

**Verdict: supported.** Every deciding value of T1680 reproduces within its frozen tolerance, and the
gates and the call follow. T1680's "refuted" stands: in `IT2a` the mean of the three correlations of
page scores is .016, p .40.

## Deciding values (`IT2a`, named order)

"Blind" was pushed before any target script or JSON was opened (db8162e5). "Target's conventions" is
the rerun after reading the code.

| Value | Target | Blind | Tolerance | Result | Target's conventions |
|---|---:|---:|---:|---|---:|
| Pages shared by ch/sh and o/qo | 21 | 21 | exact | pass | 21 |
| Pages shared by ch/sh and t/k | 73 | 73 | exact | pass | 73 |
| Pages shared by o/qo and t/k | 21 | 21 | exact | pass | 21 |
| r, ch/sh and o/qo | -.154 | -.154 | 3 decimals | pass | -.154 |
| r, ch/sh and t/k | +.019 | +.019 | 3 decimals | pass | +.019 |
| r, o/qo and t/k | +.184 | +.184 | 3 decimals | pass | +.184 |
| Mean r | .016 | .016 | 3 decimals | pass | .016 |
| p of the mean r | .400 | .402 | .028 | pass | .400 |
| Forecast, of 1,000 | 997 | 1,000 | 8.5 | pass | 997 |
| Positive control, of 20 | 20 | 19 | 5.9 | pass | 20 |
| Null arm, of 20 | 1 | 0 | 5.9 | pass | 1 |
| Call | refuted | refuted | exact | pass | refuted |

`checks.csv` compares 342 numbers, 14 of them deciding. Under the target's conventions all 342 match,
including `ZL3b`, the count order, Currier B, section and hand held, and every planted arm. There is
no failing case to list.

## The two orders for shared words

The issue's rule gives a shared word to the pair with the fewest tokens and names t/k, ch/sh, o/qo.
With shared words kept, `IT2a` has ch/sh 4,279, t/k 4,795 and o/qo 5,018 tokens, so the two disagree.
T1680's plan let the named order decide, and the task row states that order. This recount does the same.

| `IT2a` | Mean r | p | Call |
|---|---:|---:|---|
| Named order (deciding) | +.016 | .400 | refuted |
| Count order | +.032 | .345 | refuted |

## Unstated steps

`unstated.csv` gives each one with both numbers. None changes the call.

* **Permutation pool.** The T1675 plan deals a pair's scores among the pages "that have a score in that
  pair". The code deals only among entered pages, those with a score in two or more pairs. With all
  scored pages, the `IT2a` p is .402 instead of .400, and with section and hand held .353 instead of
  .291.
* **Draw order.** The seeds alone do not fix the planted copies. The blind forecast passed 1,000 of
  1,000 and its lowest mean r was .34. The target's draw order gives 997 and .19.
* **Shared-word order**, above.

The loader needed no older variant. `IT2a` has no `{...}`, and `ZL3b` matches with the braces' contents
kept.

## Text slips in the target's files

* The T1675 plan's sentence on the permutation pool does not describe the code, as above. T1680 keeps
  the step and its plan does not restate it.
* "The lowest mean r of 1,000 such copies was .19" is correct for the target's draws. It is one extreme
  draw: the blind run's was .34. It should not be read as a floor for a planted lean.

## Exposure

Before the blind push: the issue, the README and plan of T1680, T1675 and T1663, the T1600 plan, the
three `tasks.csv` rows, so every target value was known. Also the T1607 plan, report and twin list, the
T442 loader and table, and a note on the recount tolerance rule. No T1680, T1675, T1663 or T1600 script
or JSON output.

The issue names another runner and Python 3.10. This recount ran on a Mac with Python 3.14.

## Commands

From the repository root. `DL` is `~/Source/voynich-log/dl`, `<scratch>` an empty folder.
`nice -n 10`, standard library, one process at a time.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1700.py DL . results/t1700` | 0 |
| `python3.14 -I -B scripts/t1700_blind.py results/t1700` | 0 |
| `python3.14 -I -B scripts/t1700_checks.py DL . results/t1700` | 0 |
| `bash scripts/t1700_repeat.sh DL <scratch>` | 0 |

The repeat runs the three scripts again and compares `counts.json`, `blind.csv` and `checks.csv` byte
for byte. It then runs the counting script without its planted arms under `PYTHONHASHSEED` 0 to 4
(without `-I`, which would ignore the variable). All comparisons are identical.
