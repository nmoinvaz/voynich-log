# T1391: independent recount of T180

## Verdict: supported
T180's Voynich and Latin values follow from its rule once the unstated steps take the reviewed code's convention.
Counts match exactly. Ratios match within the stated tolerance. The call follows.

## Result (committed loader, letters inside {..} kept)
| row | T180 | own | tolerance | match |
|---|---:|---:|---:|---|
| tokens A | 7,072 | 7,072 | exact | yes |
| tokens B | 17,359 | 17,359 | exact | yes |
| tokens Latin | 28,750 | 28,750 | exact | yes |
| ratio A | .189 | .1903 (200 draws); .1894 (T180's 5 draws, seeds 0-4) | .0038 | yes |
| ratio B | .259 | .2588; .2589 | .0025 | yes |
| ratio Latin | .346 | .3463; .3464 | .0013 | yes |
| bar (Latin / 2) | .173 | .1732 | .0010 | yes |
| call: A, B above bar | yes | yes (A .190, B .259 vs .173) | | yes |
| A minus bar | .016 | .017 | .0013 | yes |

A/Latin = .55 and B/Latin = .75. Neither is at or below half, so the call "not combinatorial" follows.
Replaying T180's own 5 shuffles reproduces the printed values to the last digit (.18945 -> .189, .25885 -> .259, .34640 -> .346).

## Loader
The logged values reproduce only with the committed loader (letters inside {..} kept: 7,072 and 17,359). The loader with those letters deleted
gives 7,012 and 17,305 tokens, a miss, and ratios A .1922, B .2586. So the logged run used the committed loader, not the pre-T796 one.
Values from both are in checks.csv.

## Tolerance caveat (plan defect)
plan.md set SE_target = SE_own because the target draws were unknown. Reading the reviewed code after the recount shows T180 used 5 shuffles.
The rule's formula then gives SE_target = SE_own * sqrt(200/5), and every ratio passes. Under the interim assumption the A ratio misses by .00006 (.0013 vs .0012).
I judge by the rule's formula with the real draw count. The call does not depend on this: A is above the bar by .017 either way.
The shuffled MI is a draw-based value, so the ratio depends on Monte Carlo draws. Token counts and plug-in MI do not.

## Unstated steps
T180's task row and report do not state these. All are taken from the reviewed code (read after counts_primary.txt was written).
| step | plan.md primary (my guess) | reviewed convention | effect |
|---|---|---|---|
| loci | all text loci | paragraph loci only (`P`, `P0`, `Pt` etc.; labels and circular text excluded) | counts |
| word filter | drop words with ? or @ | keep a word only if it fully matches [a-z]+ (words with `'`, `?`, `@` dropped whole) | counts |
| braces {..} | delete letters (logged-time loader) | keep letters | counts; see Loader |
| alternates [a:b] | a | a | none |
| `<->` | separator | separator | none |
| `<~>` | separator | removed, joins neighbors | counts |
| comma | separator | separator | none |
| fRos and pages without a $L in A/B | included | excluded (header must match `f\d+[rv]\d?`) | counts |
| split | left n//2, right rest | same | none |
| MI | plug-in bits over tokens | same | none |
| shuffle | 200 draws | 5 draws, seeds 0-4, right halves permuted | ratio noise |
| Latin text | unknown; Bible or Pliny prefix | first 40,000 words of the Latin Bible (letters, NFC), tokens of >= 4 letters | counts |
| units for Latin | letters | letters | none |
The Latin text, the loci rule and the 5 draws are plan defects in T180's report: none of them can be recovered from the report or task row.

## Plan primary missed
My declared primary reading gave A 7,241 tokens, ratio .1881; B 17,963, .2558 (counts_primary.txt). The 64-cell grid over my guessed steps
(grid_counts.csv) hit neither count exactly (nearest: paragraph loci only, 7,020 and 17,340). That miss came from unstated steps, not from T180.

## Controls
Right half = left half: ratio .69 (need >= .5). Shuffled right half: ratio .0002 (need |r| < .01). Both pass; see controls.txt.

## Scope
Italian, Timm and Naibbe rows were not recomputed. T180 draws no inference from them to the A, B and Latin rows.

## Files
scripts/t1391_recount.py (my rebuild, controls, primary), scripts/t1391_grid.py (grid), scripts/t1391_conv.py (reviewed conventions, checks.csv).
results/t1391/: plan.md, controls.txt, counts_primary.txt, grid_counts.csv, conv_reviewed.txt, checks.csv. Two runs of t1391_conv.py are byte-identical.
Failing cases in checks.csv (file:line): logged-time loader token counts, scripts/t130_133.py:19 (informational; those rows are not the reproducing loader);
the plan-assumption rows for ratio A, scripts/t177_183.py:97-98.
