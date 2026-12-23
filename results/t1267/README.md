# T1267 · Recount of T658

**Supported.** Under the reviewed code's convention, all 3,315 deciding values match: the 89
testable pairs, every observed count and exact mean in ZL3b, GC2a and IT2a, p and BH values,
the excess set (y>o y>d o>q d>q s>q q>ch q>sh), ten pairs before the filter, the three
deficits, and the draw-based gate values. No tolerance set before the counts was exceeded.

Four non-deciding prose figures do not follow from the exact values (below). One is in the
issue's own wording of the hypothesis: q above sh is 1.63, not 1.64. A reading that treats
the quoted ratios as deciding would not call this supported.

## Draw-based values

This recount used 200 trials; T658 used 20. Scale is per 20 trials unless said.

| Value | T658 | Recount | Tolerance (3 SE) |
|---|---:|---:|---:|
| Trials recovering all three plants | 20 | 20 | 0.99 |
| Unplanted layouts with no call | 19 | 19.6 | 2.19 |
| Additional calls per trial, original | 1.40 | 1.09 | 0.80 |
| Additional calls per trial, amended | 0.20 | 0.13 | 0.26 |
| Pairs detected 16/20 or more | 51 | 51 | 0.004 |

Exploratory, looked at after the results: the original gate (at most 1 additional call per
trial) is close to this recount's mean of 1.09. About 41% of resampled 20-trial batches would
have passed it, so T658's original control failure depends on its draws. The amended value is
far inside the gate.

## Blind first pass

Committed before any T658, T586 or loader script was opened (3d8a71af, 93c3210d). The testable
count, excess set, seven replications, ten before the filter and three deficits already matched.
The cell values did not (2,024 deciding failures, `checks_first_pass.csv`), because the first
pass read different lines: 4,117 ZL lines and 3,377 links against 4,023 and 3,311.

One miss is this recount's own: T658's plan says "Pool Currier A and B", and the first pass
kept pages without a Currier label. The plan wording does not say they are dropped, but it
points that way.

## Unstated steps

`unstated.csv` puts one choice at a time back to the natural reading. Differing cells are out
of 267 (89 pairs in three readings). No single choice changes the excess set.

| Step | Reviewed convention | Observed differing | Means differing |
|---|---|---:|---:|
| Paragraph marks | starts at `<%>`, `@` or a new page; `<$>` ignored | 9 | 75 |
| Unreadable first word | dropped, the next readable word opens the line | 138 | 197 |
| Unlabeled pages | left out | 92 | 131 |
| GC2a conversion | T442 pooled table (plan names only T637) | 3 | 12 |

Joint control planting order (one target at a time, paragraph then swap) is also unstated.
The other order gives 1.12 and 0.195 additional calls per trial instead of 1.09 and 0.13.

## Text slips

| File and line | Printed | Exact |
|---|---|---|
| findings.csv:741 (F740), also issue #870 | q above sh 1.64 | 1.6347, so 1.63 |
| findings.csv:741 (F740) | 25 of 28 extra calls displaced | 24 (25 are shortages sharing a row or column) |
| results/t658/README.md:11 | IT2a y above o 1.294 | 1.295 |
| results/t658/README.md:12 | IT2a y above d 1.286 | 1.287 |

All four were already named in F1287 (T1207). Also, issue #870 gives "ZL and GC2a 1.25-1.60";
that range is GC2a's (as F740 has it), ZL's runs 1.26-1.70.

## What ran

Python 3.14.5, standard library only, one process under `nice -n 10`, data `~/Source/voynich-log/dl`.

| Command | Exit |
|---|---:|
| `sh scripts/t1267_run.sh ~/Source/voynich-log/dl <scratch>` (second full run) | 0 |
| `t1267_check.py . DL results/t1267/reviewed results/t1267/checks.csv` | 0 |
| `t1267_check.py . DL results/t1267 results/t1267/checks_first_pass.csv` | 1 |

The counts, controls and unstated files of the two runs are byte-identical (`cmp`), and so are
both check files. The runner is this Mac, not the surface-laptop-4 named in the issue.

## Limits

* Before the counts, a text search of findings.csv also showed F685 (T586), F715, F718, F727,
  F729 and F1287 (T1207), so the slips above are not blind finds.
* After the first comparison, two faults in `t1267_check.py` were fixed: it compared `q→ch`
  with `q->ch`, and it read F740's GC2a ratio range as covering ZL too. Checks on the audit
  table and controls.md were completed then.
* Controls use this recount's own random draws, so per-trial rows were not compared.
* The reviewed convention was rewritten in `t1267_lib.py`; no T658 or T586 script was run or
  imported. GC2a uses T442's table file.
