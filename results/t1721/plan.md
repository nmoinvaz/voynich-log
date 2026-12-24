# T1721 plan: recount of T699 (F781)

Issue #1327. Written before any count.

## Read before the blind push

Issue #1327, results/t699/ (report.md, plan.md, controls.md, tables.md), results/t695/ (report.md,
plan.md, controls.md, tables.md, the heads of controls.log and score.log), the T699 and T695 rows of
tasks.csv, and the file names under dl/. The IVTFF transcriptions in dl/ are read as input data.

## Two stages

1. **Blind.** Everything those files define: the Voynich's D (ZL B, IT2a B), its paragraph-final and
   first-word D, and the band. The generator (T595's pair over T581, T525, T579, T580) is not defined
   in the allowed files. Its values are marked "cannot run blind", and the missing steps are listed.
2. **After the blind push.** Read the reviewed code, list each convention taken from it in
   unstated.csv, rebuild the generator in my own standard-library code, and judge the generator values.

## Measure

D is the mean over continuing lines of (last word's length minus the mean length of the other words),
divided by the population SD of all word lengths on those lines. Length counts EVA glyphs (ch, sh,
cth, ckh, cph, cfh as one glyph each). Lines of at least four words. A line's first word is dropped,
and the line before it leaves the sample, when the word is never seen inside a line or its join with
the previous line's last word is commoner than the word. Band: ZL B's D times 1.2 and 0.8.

## Deciding values and tolerances

| # | Value | Target | Tolerance |
|---:|---|---|---|
| 1 | p 1, B median D over seeds 980-984 | -.277 | .0005 |
| 2 | ZL B D | -.245 | .0005 |
| 3 | Band | -.294 to -.196 | .0005 each end |
| 4 | p 1, traits kept of 12 (T478 reading) | 12 | exact |
| 5 | p 0, B median D | -.092 | .0005 |
| 6 | p 1, lowest and highest seed D | -.296, -.218 | .0005 each |
| 7 | p 1, median share of continuing lines ending in a respelled word | 21.8% | .05 points |
| 8 | p 1, median paragraph-final D | -.117 | .0005 |

Gates: p 0 equals T595's B texts byte for byte; every text reads back (recovered at least 98.5%).
Call: favored if p 1's median D is in the band and it keeps all 12 traits.

The tolerances above assume the target's seeds and random streams can be reproduced, so each value is
an exact count. If a stream cannot be reproduced with the standard library (the target ran NumPy),
rows 1 and 5 to 8 become draw-based: match within 4 * sqrt(SE_target^2 + SE_own^2) plus half the last
printed digit. SE of a five-seed median is 1.2533 * sd(seed values) / sqrt(5). SE of a single extreme
seed is sd(seed values). Shares at 0 or 1 use the pooled rule of the issue. Set or dict order, if it
matters, is reported over PYTHONHASHSEED 0 to 4.

p .5 values, traits under p 0, overrun counts and IT2a B are reported beside and decide nothing.

## Verdict

supported if every deciding value matches and the gates and call follow. refuted if one fails, with a
concrete case. undecided if a check cannot run.

## Controls and abstaining

The Voynich D (rows 2 and 3) is checked first, as the positive control of the measure. No generated
text is scored until it has been reported. If the generator cannot be rebuilt from my own code, rows
that need it are not run and the verdict is undecided.
