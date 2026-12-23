# T1260: recount of T528, hand habits in herbal B

**Verdict: supported.** All 53 checks pass under T528's conventions (`checks.csv`). There are no
failing cases.

| Value | T528 | Recount | Before reading its code |
|---|---|---|---|
| `a` gap, hand 2 minus 3+5 | +.00094 | +.00094 | +.01185 |
| `a` p | .739 | .739 | .307 |
| `a` z | -0.64 | -0.64 | -0.01 |
| planted `a` gap at 10% | .012 | .0122 | .0113 |
| `a` detections of 20 | 20 | 18.6 | 0.7 |
| `o` detections of 20 | 5 | 2.7 | 1.3 |
| `erun` detections of 20 | 9 | 10.7 | 11.8 |
| `final` detections of 20 | 1 | 2.5 | 1.3 |

Recount detection counts are 20 times the rate over 200 draws of my own.

Exact matches: page, line, hand and quire counts, the `o`, `a` and `erun` gaps and page-value means
(to 1e-12), and all four observed t^2 (to 1e-9). On T528's own 20 draw seeds the three planted gaps
also match to 1e-12.

## Independence

- Before the counts in `blind.json` were pushed (commit 5e29d950), I read issue #863,
  `results/t528/plan.md`, F610 and the transcription. I listed the file names in `results/t528/`.
- I remember no T528 or T520 code from an earlier task.
- After that push I read `t528_hands_10pct.py`, `t520_line_hands.py`, their parse helpers and T528's
  two logs. So `t1260_reviewed.py` was written with T528's numbers in view. It imports none of
  their code.
- The tolerances in `plan.md` were not changed.
- Run on macmini-m5-pro with Python 3.14, not on the runner the issue names.

## Commands

All with `nice -n 10 python3.14 -I -B`, one process.

| Command | Exit |
|---|---|
| `scripts/t1260_recount.py --out results/t1260/blind.json > results/t1260/blind.log` | 0 |
| `scripts/t1260_reviewed.py --out results/t1260/reviewed.json > results/t1260/reviewed.log` | 0 |
| `scripts/t1260_check.py` | 0 |

A second run of each wrote byte-identical files. `t1260_recount.py` gained a `__main__` guard after
the blind push; its output did not change.

## Unstated steps

`plan.md` names T520's estimator by file and does not describe it. Each row undoes one of the
reviewed code's steps alone. Full sources and effects are in `unstated.csv`.

| Step | Reviewed code | `a` gap | `a` detections of 200 |
|---|---|---|---|
| (all reviewed) | | +.00094 | 186 |
| words | only a-z words kept | +.00102 | 185 |
| tilde | `<~>` joins words | +.00092 | 186 |
| compound | `ch sh cth ckh cph cfh` are one glyph | +.00099 | 176 |
| oa | context is paragraph start, word and glyph place, both neighbors | +.01280 | 10 |
| erun | context is both neighbors | +.00094 | 186 |
| final | context is paragraph end and second-last glyph | +.00094 | 186 |
| minn | back off below 20 positions | +.00081 | 194 |
| shift | planted gap is planted pages minus the others | +.00094 | 186 |

The line filter, `final` classes, z and the `o`/`a` denominator were also unstated. My blind choice
matched on each.

## What the result depends on

- The context model for `o` and `a` carries the result. With the previous glyph as the only context,
  the `a` control fails (10 of 200), and T528's rule would give control-failed.
- The `a` control's pass is not certain under T528's own estimator. At 186 of 200 per draw, 20 fresh
  draws reach the bar of 18 about 84% of the time.

## Text slips

- `results/t528/plan.md:72` gives the smallest p inside quire F as .014. It is .029 (2 of 70): the
  groups are 4 and 4, so a split and its complement have the same t^2. The row is exploratory.
- `findings.csv:611` calls +.00094 the "a-rate gap". It is the gap in context-adjusted values. The
  raw `a` rate gap is +.0113 (9.71% in hand 2, 8.58% in hands 3+5).

## Not compared

F610 does not cite T528's quire yardstick, block null, hand-pair rows, p < .05 counts or median p.
I did not recount them.
