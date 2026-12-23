# T1468: recount of T419d

**Verdict: refuted under the plan's rule.** Every measured value matches. The shuffle-only control
gate fails in three cells with new random streams, so three of the six verdicts read
control-failed instead of the logged call.

## The failing case

A, closing unit vs body, ZL: Delta -.202 (logged -.200) and z -24.8 (logged -27.7) both match.
The shuffle-only draw gives z +2.78. The rule needs |z| < 2, so the cell fails its control and
"A M1: budget" reads "control-failed".

| Cell | Shuffle-only z, recount | Logged | Verdict, logged | Verdict, recount |
|---|---:|---:|---|---|
| A M1 ZL | +2.78 | -1.0 | budget | control-failed |
| A M2 i-run ZL | -2.18 | -0.2 | undecided | control-failed |
| B M2 e-run ZL | +2.62 | +0.9 | undecided | control-failed |

All three z values are within their 4 SE tolerance. The pass flags and verdicts were set to exact
before any count, and that is kept. The gate reads one draw, which a sound shuffle fails about one
time in 22. Over 1000 draws per cell the share is .039 to .052, and all 12 gates pass together in
57% of runs (exploratory, explore.txt). Without the gate, all six calls match the report.

## Numbers

| Group | Pass | Total |
|---|---:|---:|
| Deciding | 168 | 174 |
| Not deciding (T419d2, i-run means) | 151 | 154 |

- All 24 token counts and raw r match exactly. All Delta and z match within tolerance.
- The planted budget is found in all 12 cells.
- The six deciding failures are the three pass flags and the three verdicts above.
- The loader keeps {...} letters, as it did when T419d was logged. There is no second set of values.
- Exploratory: T419's script, run unchanged after the recount was committed, writes a file
  identical to results/t419d/t419d.md.

## Text slips

- findings.csv:461 (F460) and results/t419/SUMMARY.md:11: mean i-run "daiin 1.71, okaiin 1.63,
  qokaiin 1.55". The recount gets 1.76, 1.59 and 1.47 in B (ZL; IT2a 1.76, 1.57, 1.47). aiin 1.89
  matches. No committed script computes these means, and the variants in explore.txt do not give
  them either. They do not decide the verdict.

## Unstated steps

The report does not define the units, the splits, the natural texts or the effect of a failed
control. unstated.csv lists each with the convention taken from the code.

## What ran

Sources before the blind pass: the report, the T419 task row, F460, the issue and only the
docstring of scripts/t419d_length_budget.py. The code was read after commit 4b3dfe16.
Python 3.14, standard library, one process at nice 10. <dl> is ~/Source/voynich-log/dl.

| Command | Exit |
|---|---:|
| python3.14 -I -B scripts/t1468_blind.py <dl> results/t1468/blind.csv | 0 |
| python3.14 -I -B scripts/t1468_recount.py <dl> results/t1468/recount.csv (twice, cmp equal) | 0 |
| python3.14 -I -B scripts/t1468_checks.py . results/t1468/recount.csv results/t1468/checks.csv (twice, cmp equal) | 0 |
| python3.14 -I -B scripts/t1468_explore.py <dl> results/t1468/recount.csv > results/t1468/explore.txt | 0 |
| python3.14 -I -B scripts/t419d_length_budget.py ~/Source/voynich-research <dl>/bible <scratch>/work <dl> <scratch>/t419d.md | 0 |

The first run of the blind script stopped on a zero shuffle spread; the guard was added and it was
run again.
