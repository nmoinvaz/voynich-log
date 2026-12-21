# T385b: jar labels named again in recipes

Rules fixed in nmoinvaz/voynich-log#29 before the run. d = share of eligible types present in an S-B sample of the comparison's size (200 paragraph draws) minus the share present in the comparison section. Baseline: 2000 sets of non-label paragraph types matched by rest count (1, 2-3, 4-9, 10-29, 30+) and glyph length (<= 3, 4, 5, 6, 7+). p = share of baseline sets with d >= the label d.

## Rules (copied from the pre-registration in #29; added to this file after the run)

- Supported if the effect is >= +10 points with p < .01 in both transcriptions and the pseudo-label negative control does not reach the same bar. Refuted if the effect is < +3 points or p >= .2 in both. Else undecided.
- Positive control: half the eligible label types inserted once into random S-B paragraphs must come out supported.
- Negative control: non-label types from the pharma pages' own paragraphs, matched to the labels' bands.
- The power rows (each label inserted once or twice), the p (labels lower) column and the Lc/Lf rows were added after a smoke run had shown the control failing. They are post hoc.

## ZL

Pharma label types 226 (Lc + Lf), eligible (>= 1 token in the rest) 89. Tokens: S-B 10,820, H-B 3,447, B-B 6,226, rest 18,168, pharma paragraphs 2,302.

| Comparison | Eligible labels | Labels present in S-B sample | in H-B | d label | d baseline (median) | Effect (points) | p (labels higher) | p (labels lower) | Outcome |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Control +: S-B with half the label types inserted once, vs H-B | 89 | 0.642 | 0.697 | -0.055 | -0.016 | -3.9 | 0.8270 | 0.1730 | refuted |
| Post hoc power row: every label type inserted once | 89 | 0.694 | 0.697 | -0.003 | -0.018 | +1.5 | 0.3570 | 0.6430 | refuted |
| Post hoc power row: every label type inserted twice | 89 | 0.793 | 0.697 | +0.097 | -0.018 | +11.4 | 0.0015 | 0.9985 | supported |
| Voynich S-B vs H-B (with negative control: pharma-paragraph pseudo-labels) | 89 | 0.559 | 0.697 | -0.137 | -0.018 | -11.9 | 0.9990 | 0.0010 | refuted |
| Exploratory: S-B vs B-B | 89 | 0.643 | 0.573 | +0.070 | -0.034 | +10.5 | 0.0095 | 0.9905 | supported |
| Exploratory: container labels (Lc) only, S-B vs H-B | 3 | 0.333 | 0.667 | -0.333 | +0.000 | -33.3 | 0.9675 | 0.0980 | refuted |
| Exploratory: fragment labels (Lf) only, S-B vs H-B | 88 | 0.552 | 0.693 | -0.141 | -0.014 | -12.7 | 0.9990 | 0.0010 | refuted |

- Negative control (pharma-paragraph pseudo-labels, 200 matched sets, mean 89 types): median effect -1.8 points (p 0.6705); share of sets reaching the bar 0.01. Labels vs pseudo-labels: p 0.990 (exploratory).
- Positive control: FAIL. Negative control below the bar: pass.

## IT2a

Pharma label types 226 (Lc + Lf), eligible (>= 1 token in the rest) 92. Tokens: S-B 10,673, H-B 3,432, B-B 6,227, rest 18,024, pharma paragraphs 2,282.

| Comparison | Eligible labels | Labels present in S-B sample | in H-B | d label | d baseline (median) | Effect (points) | p (labels higher) | p (labels lower) | Outcome |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Control +: S-B with half the label types inserted once, vs H-B | 92 | 0.623 | 0.707 | -0.084 | -0.013 | -7.1 | 0.9735 | 0.0270 | refuted |
| Post hoc power row: every label type inserted once | 92 | 0.702 | 0.707 | -0.005 | -0.013 | +0.8 | 0.4215 | 0.5790 | refuted |
| Post hoc power row: every label type inserted twice | 92 | 0.792 | 0.707 | +0.085 | -0.013 | +9.9 | 0.0050 | 0.9950 | undecided |
| Voynich S-B vs H-B (with negative control: pharma-paragraph pseudo-labels) | 92 | 0.561 | 0.707 | -0.146 | -0.011 | -13.5 | 0.9995 | 0.0005 | refuted |
| Exploratory: S-B vs B-B | 92 | 0.650 | 0.587 | +0.063 | -0.035 | +9.8 | 0.0160 | 0.9840 | undecided |
| Exploratory: container labels (Lc) only, S-B vs H-B | 5 | 0.599 | 1.000 | -0.401 | +0.026 | -42.7 | 0.9935 | 0.0075 | refuted |
| Exploratory: fragment labels (Lf) only, S-B vs H-B | 90 | 0.553 | 0.700 | -0.147 | -0.012 | -13.5 | 0.9995 | 0.0005 | refuted |

- Negative control (pharma-paragraph pseudo-labels, 200 matched sets, mean 92 types): median effect -0.5 points (p 0.5465); share of sets reaching the bar 0.00. Labels vs pseudo-labels: p 0.995 (exploratory).
- Positive control: FAIL. Negative control below the bar: pass.

## Verdict

- control-failed (ZL: refuted, effect -11.9 points, p 0.9990; IT2a: refuted, effect -13.5 points, p 0.9995)
