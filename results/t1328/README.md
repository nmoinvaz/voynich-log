# T1328: recount of T770

**Supported.** All 127 deciding rows match, and all 406 rows pass under the issue's rule. T770's
call, glance holds, follows from the recount on ZL3b and IT2a.

## Values

| Value (ZL3b) | T770 | Recount |
|---|---:|---:|
| Units | 2027 | 2027 |
| Seven-pair total, second word | 117 | 117 |
| E, page exchange | 137.9 | 137.87 |
| O/E, page | 0.85 | 0.85 |
| E, opener class held | 129.8 | 129.77 |
| O/E, class held | 0.90 | 0.90 |
| Control O/E, first word | 1.61 | 1.61 |
| Gate, detected under both, of 20 | 20 | 20 |
| Gate, IT2a, of 20 | 16 | 19.3 (193 of 200) |

## Tolerance rule

plan.md froze the issue's rule: 4 SE of the difference plus half the last printed digit. It decides.
The 3 SE limit (own SE only, plus half digit) is printed in checks.csv and does not decide.
Six rows fail it:

| Row | T770 file:line | T770 | Recount | Deciding |
|---|---|---:|---:|---|
| IT2a gate, detected both | results/t770/t770.md:28 | 16 | 19.3 | yes |
| F862 IT2a gate | findings.csv:863 | 16 | 19.3 | yes |
| ZL3b gate, null sd | results/t770/t770.md:27 | 9.00 | 9.007 | no |
| IT2a B second word, p | results/t770/t770.md:44 | .9934 | .9907 | no |
| ZL3b third word, class, top | results/t770/t770.md:52 | 1.16 | 1.145 | no |
| the same value | results/t770/README.md:21 | 1.16 | 1.145 | no |

The IT2a gate is the one that matters, since 16 is the threshold. It is not a counting error: the
exploratory replay below returns 16 from T770's own random stream. 16 is a low draw. The threshold
was met with no margin, but other seeds do better, not worse.

## Blind pass

Committed before any T770 or T767 code was opened (blind.json, checks_blind.csv): 71 of 127 deciding
rows failed, with 2059 units, 120 against 139.6 on ZL3b. The call was already glance holds. The cause
is one unstated step, the page set. Under the reviewed code's convention every count matches. See
unstated.csv.

## Exploratory, after the results

scripts/t1328_explore.py replays T770's gate draw order with this recount's units and exact p, then
runs its swap rule on seeds 1 to 10. It reproduces 20 and 16. Its first version left out the draws
of the class-held nulls, gave 20 and 19, and was corrected. It was run twice, with identical output.

## What ran

One process, nice 10, python3.14 -I -B, standard library, on a Mac (the issue named
surface-laptop-4 and Python 3.10).

| Command | Exit |
|---|---:|
| `t1328_recount.py ~/Source/voynich-log/dl/ivtff blind.json` | 0 |
| `t1328_check.py results/t770 blind.json checks_blind.csv` | 0 |
| `t1328_recount.py ~/Source/voynich-log/dl/ivtff recount.json --mode=reviewed` | 0 |
| `t1328_check.py results/t770 recount.json checks.csv` | 0 |
| `t1328_explore.py ~/Source/voynich-log/dl/ivtff explore.json` | 0 |

A second run of the blind pass, the recount and the check matched byte for byte (cmp). blind.json
was made by the script as first committed. Later edits added the reviewed mode and a main guard.

The gate uses 200 copies and exact permutation p, where T770 used 20 copies and 10,000 draws.

## Limits

- Before the blind counts, the rows of T658 and T767 in tasks.csv and findings F858 and F859 were
  also read, beyond T770's row and F862. They hold no T770 unit count or total.
- Not checked: T770's fixture and mutants, its separate parser, its rerun, the figure's drawing.
- IT2a reads the same pages as ZL3b.

## Text slips

- findings.csv:863 (F862) says "so the scribe takes only where the run above began, and T767's lean
  was not a general tie between neighbor lines". results/t770/t770.md:77 says the result does not
  show how the scribe chose an opener. results/t770/t770.md:81 says T770 cannot say whether T767's
  lean is noise (the same lines are results/t770/notes.md:3 and :7). F862 claims more than the
  report does; the first clause does not follow from a missing tie at the second word.
- results/t770/t770.md:25, "Detected, page only": the column counts every copy detected under the
  page exchange, those also detected under both included.
