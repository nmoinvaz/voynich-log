# T1115: replay of T829

**Supported.** Every decisive number in the replayed scope reproduces exactly: 55 quoted numbers and 308
JSON values, none different. F923 stands. This is a rerun of the same code, not an independent check of
the method. The gate and after-score plant are a declared subset.

## Scope

| Part | Replayed | Result |
|---|---|---|
| fixture, placebo, score | full | 3 files byte-identical (251 values) |
| gate | ZL, match and junction, 200 runs each | 48 values, 0 differ |
| after | ZL, 200 runs | 9 values, 0 differ |
| graph | full | 46 lines, 1 differs (machine name in the footer) |

gate.json and after.json differ in bytes only because they hold the subset.

**Not replayed:** the IT2a gate and after-score plant, and the ZL gate arms nothing, drift, line and
shorten. So F923's "other arms 0", its IT2a planted +.051 and the README's IT2a gate counts rest on the
original run alone.

## Compared numbers

Logged values are from results/t829/README.md, F923 and F942. Also in compare.csv.

| Quantity | Logged | Replayed | Match |
|---|---:|---:|---|
| B ZL free D | +.097 | +.097 | yes |
| B ZL free p | .001 | .001 | yes |
| B ZL held D | +.043 | +.043 | yes |
| B ZL held p | .001 | .001 | yes |
| B ZL two last glyphs held D | +.019 | +.019 | yes |
| B ZL two last glyphs held p | .001 | .001 | yes |
| B ZL certain spaces only D | +.034 | +.034 | yes |
| B ZL certain spaces only p | .001 | .001 | yes |
| B IT free D | +.093 | +.093 | yes |
| B IT free p | .001 | .001 | yes |
| B IT held D | +.043 | +.043 | yes |
| B IT held p | .001 | .001 | yes |
| B IT two last glyphs held D | +.024 | +.024 | yes |
| B IT two last glyphs held p | .002 | .002 | yes |
| B IT certain spaces only D | +.043 | +.043 | yes |
| B IT certain spaces only p | .001 | .001 | yes |
| A ZL free D | +.066 | +.066 | yes |
| A ZL free p | .001 | .001 | yes |
| A ZL held D | +.033 | +.033 | yes |
| A ZL held p | .009 | .009 | yes |
| A ZL two last glyphs held D | +.025 | +.025 | yes |
| A ZL two last glyphs held p | .011 | .011 | yes |
| A ZL certain spaces only D | +.018 | +.018 | yes |
| A ZL certain spaces only p | .11 | .11 | yes |
| A IT free D | +.075 | +.075 | yes |
| A IT free p | .004 | .004 | yes |
| A IT held D | +.032 | +.032 | yes |
| A IT held p | .020 | .020 | yes |
| A IT two last glyphs held D | +.032 | +.032 | yes |
| A IT two last glyphs held p | .001 | .001 | yes |
| A IT certain spaces only D | +.032 | +.032 | yes |
| A IT certain spaces only p | .020 | .020 | yes |
| B ZL call | supported | supported | yes |
| B IT call | supported | supported | yes |
| verdict | supported | supported | yes |
| B ZL held over free | .44 | .44 | yes |
| B IT held over free | .46 | .46 | yes |
| B ZL held D (T839) | +.0426 | +.0426 | yes |
| B IT held D (T839) | +.0430 | +.0430 | yes |
| B ZL free D (T839) | +.0966 | +.0966 | yes |
| B IT free D (T839) | +.0934 | +.0934 | yes |
| placebo ZL D | +.005 | +.005 | yes |
| placebo IT D | +.003 | +.003 | yes |
| placebo ZL p | .32 | .32 | yes |
| placebo IT p | .39 | .39 | yes |
| B ZL movable under hold (%) | 86 | 86 | yes |
| B ZL E2 | +.002 | +.002 | yes |
| B ZL E3 | -.003 | -.003 | yes |
| gate ZL match supported | 200 | 200 | yes |
| gate ZL match held D | +.073 | +.073 | yes |
| gate ZL match free D | +.096 | +.096 | yes |
| gate ZL junction supported | 0 | 0 | yes |
| gate ZL junction free calls | 200 | 200 | yes |
| gate ZL junction held D | +.001 | +.001 | yes |
| after ZL two-glyph planted D | +.046 | +.046 | yes |

The junction arm's held calls are 0 supported, 183 refuted, 17 undecided, as in gate.json.

## Commands

| Command | Exit |
|---|---:|
| `gtimeout 18000 scripts/t1115_run.sh > results/t1115/run.log 2>&1` | 0 |
| `python -I -B scripts/t1115_compare.py` | 0 |

The run took 19:10 to 20:00 on the coordinator Mac, at nice 10 with one pool worker. Python 3.14 and
numpy, as scripts/t829_run.sh. No solver.

## Changes around the old scripts

| File | What it does |
|---|---|
| scripts/t1115_run.sh | runs the steps into results/t1115/replay/ |
| scripts/t1115_wrap.py | one pool worker; ZL and two arms for gate and after |
| scripts/t1115_t829_graph.py | t829_graph.py with the output folder line changed |
| scripts/t1115_compare.py | writes compare.csv; compare.out is its output |

The old scripts are unchanged. No disagreement with the old text was found.
