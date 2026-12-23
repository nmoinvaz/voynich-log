# T1437: recount of T075, T076 and T077

**Verdict: supported.** All 58 rows in checks.csv pass: every number in the three report tables and
in F073, F074 and F075, and the three control-failed calls. No concrete failing case.

The pass holds under the reviewed code's conventions for the steps the reports and task rows leave
open, with the reader that deletes `{..}` letters (the one in use when the three were logged).

## What ran

Python 3.14 standard library, one process at nice 10. Data: ~/Source/voynich-log/dl (ZL3b-n.txt is
byte-identical to the copy the reviewed code reads).

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1437_recount.py ~/Source/voynich-log/dl results/t1437/blind.json` | 0 |
| `python3.14 -I -B scripts/t1437_reviewed.py ~/Source/voynich-log/dl results/t1437` | 0 |
| same, second run into <scratch>, then `cmp` of recount.json, checks.csv, blind.json | 0 |

plan.md and blind.json were committed and pushed before any reviewed script was opened.
t1437_reviewed.py imports nothing from the reviewed scripts.

## Blind pass

The natural reading did not reproduce the tables. It matched only T076 B's word count and T077 B's
rest count and rho. The main gaps were Latin length (40000 words against 30000), short lines, and
tie handling in Spearman.

Two calls sat differently there. T075's positive control scored +0.19 against the 0.2 bar. T077's
positive control reached -0.60 over 5 rests (seed 0), which would pass.

## Committed reader against the logged one

With brace letters kept, 8 values move. No call changes.

| Value | Logged reader | Committed reader |
|---|---:|---:|
| T075 A rho with mid-line d | +0.78 | +0.79 |
| T075 A rho with mid-line s | +0.81 | +0.79 |
| T075 A difference | -0.03 | -0.00 |
| T076 B m-words | 442 | 441 |
| T077 A rho | +0.83 | +0.60 |
| F073 rho range top | 0.81 | 0.79 |

## Unstated steps

unstated.csv lists them with the effect of each. Only U8 changes a call, and only by allowing a
rank correlation on 2 points.

Two points matter for reading the findings:

- The reviewed Spearman does not average tied ranks. With average ranks 34 of 55 values change.
  All three controls still fail: T075 positive +0.05, T076 positive -0.03.
- T077 ranks on rest order taken from a set. No surpluses tie in Voynich A or B, so its values do
  not depend on that order.

## Exploratory, after the results

T077 positive control with more Latin, reviewed conventions, 200 seeds each:

| Latin words | Shared rests | Seeds with a rho | Seeds reaching -0.4 |
|---:|---:|---:|---:|
| 30000 | 2 | 0 | 0 |
| 60000 | 4 or 5 | 129 | 81 |
| 120000 | 6 or 7 | 200 | 13 |
| 240000 | 9 or 10 | 200 | 0 |

"Only 2 shared rests" comes from the 30000-word cut. More text does not give a control that works
reliably.

## Text slips

1. results/t076.md:4 and findings.csv:75 (F074): the plain-Latin control has no mid-line n-word for
   any of its 20 stems. The -0.94 rho is the order of tied zeros, so -0.94 and -1.63 are not
   correlations. With average ranks they are undefined.
2. findings.csv:76 (F075): "s- and d- forms of a rest rising at line start together" does not follow
   from a positive rank correlation. In A, `y` and the bare word fall for both, and d- falls
   slightly for `aiin` and `ol`. In B, d- falls for `al`.
3. tasks.csv:77 (T076): the title names -am against -an/-ain. The rule and code use every final m
   and n.
