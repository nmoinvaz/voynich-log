# T1519: recount of T174, words copied from the line above

## Verdict: refuted, narrowly

Every number reproduces, and A and B stay under the 1.2 bar. One deciding row fails: the call that
the copy control passes.

T174's rule is ratio >= 1.2 with p < 0.01, and its control "must pass". The code ran 50 draws, so p
cannot fall below 1/51 = 0.0196. The control gives ratio 2.14 with p 0.020, which fails that rule.
findings.csv:177 records it as "(passes)". It passes only on the ratio. plan.md set this as a failing
row before any count.

Exploratory: with 1,000 draws the control has p 0.001 and ratio 2.12, so it passes the full rule.
The call on A and B (ratio 1.10 and 1.13) does not depend on this.

## Numbers

| Text | Words | Match above | Shuffled, T174 / recount | Ratio, T174 / recount | p, T174 / recount |
|---|---:|---:|---:|---:|---:|
| A | 10,257 | 12.48% | 11.33 / 11.29% | 1.10 / 1.105 | 0.020 / 0.020 |
| B | 22,228 | 11.49% | 10.15 / 10.22% | 1.13 / 1.123 | 0.020 / 0.020 |
| Timm | 10,283 | 16.66% | 15.92 / 15.81% | 1.05 / 1.054 | 0.020 / 0.020 |
| Latin | 28,800 | 5.27% | 5.14 / 5.13% | 1.02 / 1.026 | 0.176 / 0.176 |
| Latin with copies | 28,800 | 24.31 / 24.05% | 11.33 / 11.34% | 2.14 / 2.122 | 0.020 / 0.020 |

34 of 35 deciding rows pass (checks.csv). Naibbe is taken as printed. No tolerance was changed.

The committed convention keeps letters inside {...} and gives the printed word counts and match
shares exactly. With them deleted, A has 10,285 words and 12.88% (ratio 1.10), B 22,263 and 11.57%
(1.12); see loaders.csv.

## What ran

Run from the repository root with python3.14 at nice -n 10, one process. TIMM is
voynich_phase6/data/timm_generated_text.txt in the research archive.

| Command | Exit | Output |
|---|---:|---|
| `python3.14 -I scripts/t1519_recount.py TIMM` (before reading the code) | 0 | blind.csv |
| `python3.14 -I scripts/t1519_checks.py TIMM results/t1519` | 0 | checks.csv, loaders.csv |
| both again, compared with cmp | 0 | identical |
| `scripts/t1519_checks.py TIMM <scratch> --draws 1000` (exploratory) | 0 | draws1000.csv |
| `python3.14 -I scripts/t1519_explore.py TIMM` (exploratory) | 0 | exploratory.csv |
| t174() and texts() of scripts/t170_176.py, after the counts were pushed (exploratory) | 0 | replay.txt |

The replay gives T174's table, Naibbe row included, line for line. No value depends on set order.

## Blind pass

Read before it: the issue, the report, T174's and T1519's rows, F176 and the script's two-line
docstring. It used natural readings and got different word counts for A, B and Timm. Its ratios were
1.12, 1.12, 1.16 and 1.08 (Latin), all under 1.2, and 2.44 for the control.

## Unstated steps

See unstated.csv. The largest effects:

- Timm's own lines are discarded and recut into 9 words a line, 20 lines a page. With its own lines
  the ratio is 1.14, not 1.05. Still under the bar.
- The Latin line width (8 words) sets its ratio: 1.08 in the first pass at 10 words, 1.03 at 8.
- A "word within one edit" counts ch, sh and the benched gallows as single glyphs.

## Text slips

1. findings.csv:177 (F176), "Latin with copies from above (passes)": it fails p < 0.01 as run.
2. tasks.csv:175 (T174), "p < 0.01" with 50 draws is unreachable, for the control as well as for A
   and B. F176's limit note mentions only that "the ratio fails anyway".
3. tasks.csv:1520 (T1519), "gives 2.14 and passes": same point.
