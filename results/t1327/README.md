# T1327: recount of T712 (F800)

**Verdict: refuted under the fixed rule.** Two statements in F800 fail. A third deciding row fails on
draw noise. The main result reproduces: hand 1 is level in ZL3b and mixed in IT2a, under the reviewed
code's conventions.

## Deciding failures (3 of 161)

| Row | T712 | Recount | What it is |
|---|---|---|---|
| F800: quire C O/E | 1.49 | 1.48 | 48 / 32.330 = 1.4847. F800 rounded the report's 1.485 a second time. |
| F800: F is the only quire not significant alone | F | A and F | Quire A's exact p is .0521 (`exact_p.json`). T712's .0490 came from its draws. |
| Quire D, false positives of 20 | 1 | 0 | Draw noise. With 0 of 20 the planned standard error is 0, so the tolerance was too tight. It is unchanged. |

The second row's own p values pass: .0490 is within tolerance of my .0542. The statement built on the
.05 line does not hold. The exact p was computed after seeing the draws (exploratory). The row fails
with or without it.

## Tolerances

`plan.md` froze 3 own standard errors plus half the last digit as deciding. Issue #930 words 4 standard
errors of the difference plus half the last digit, and the coordinator confirmed during the run that the
issue's rule decides. `checks.csv` has both (`pass` is the plan's, `pass_issue` the issue's). Every row
gets the same result under both.

## What reproduces (ZL3b, hand 1)

| Quire | A | B | C | D | F | G | Pooled |
|---|---|---|---|---|---|---|---|
| T712 O/E | 1.219 | 1.285 | 1.485 | 1.372 | 1.074 | 1.454 | 1.334 |
| Recount | 1.219 | 1.285 | 1.485 | 1.372 | 1.074 | 1.454 | 1.334 |
| Exact p (exploratory) | .052 | .0032 | .000025 | .0032 | .403 | .0029 | |

| Value | T712 | Recount |
|---|---|---|
| rho (interval) | .20 (-.92 to 1.00) | .20 (-.92 to 1.00) |
| Heterogeneity H, p, ZL3b | 6.06, .311 | 5.96, .305 |
| Heterogeneity H, p, IT2a | 8.89, .118 | 8.99, .112 |

Over all compared values, 846 of 851 pass. The two other failures do not decide: IT2a quire B false
positives (1 against 0) and IT2a quire G gate cut (32 against 31).

## The level call rests on an unstated parse step

The reviewed code opens a line with the first word made wholly of a-z. Words with `?`, `@nnn;` or
capitals are skipped, and a line with none is dropped, joining its neighbors. Neither the plan nor
the report says so. Taking the first glyph of the line instead moves hand 1's ZL3b heterogeneity p
from .305 to .179, under the rule's .2: **the call becomes mixed, not level**. rho and its interval
do not move.

The blind first pass (`counts.json`, `checks_blind.csv`) used my own reading and failed 67 deciding
rows. All steps and their effects are in `unstated.csv`: skipped words, only pages with `$L`, fRos not
read, paragraph starts, the plant procedure, folio numbering, bench gallows and header sources.

## Text slips

| File | Line | Slip |
|---|---|---|
| `results/t712/plan.md` | 26 | "IT2a differs only in hand 1's F (24 paragraphs) and E (15)." E is 15 in both. B (27), C (38), D (23) and Q (5) also differ, as do hand 2 and 3 quires. |
| `findings.csv` | 801 | F800: quire C's O/E is 1.48, not 1.49. The issue body and T1327's row repeat it. |
| `findings.csv` | 801 | F800: F is not "the only one not significant alone". |
| `results/t712/notes.md` | 5 | Same claim about F. |
| `results/t712/t712.md` | 145 | Same claim about F. |

## What ran

Python 3.14 standard library, one process at `nice -n 10`, on macOS (the issue names surface-laptop-4
and Python 3.10). Each command ran twice and the outputs were identical under `cmp`. All exited 0.

```
python3.14 -I -B scripts/t1327_recount.py blind results/t1327/counts.json
python3.14 -I -B scripts/t1327_recount.py reviewed results/t1327/counts_reviewed.json
python3.14 -I -B scripts/t1327_check.py results/t1327/counts_reviewed.json results/t1327/checks.csv
python3.14 -I -B scripts/t1327_check.py results/t1327/counts.json results/t1327/checks_blind.csv
python3.14 -I -B scripts/t1327_exact_p.py results/t1327/exact_p.json
python3.14 -I -B scripts/t1327_unstated.py results/t1327/unstated.csv
```

The blind run's output is unchanged from its first commit.

## Limits

- Before the counts, a text search also showed me the task rows of T658, T662, T668, T701, T707, T743
  and T1293 and findings F740, F760, F1301 and F1385 (listed in `plan.md`). No T712 or T658 script or
  output was opened until the blind pass was pushed.
- The shift-model table is out of scope. F800's later comments from T743 and T1216 were not compared.
