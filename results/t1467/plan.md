# T1467 plan (issue #1070): independent recount of T421d and T421d2

Written before any count. Python 3.10 standard library, one process at below-normal priority.
Solver: not used (stdlib only); `git log -1 --format=%h -- solver` = 73d38a1c.
Sources read before planning: results/t421d/t421d.md, results/t421d2/t421d2.md, results/t421/SUMMARY.md,
tasks.csv row T421, F473 in findings.csv, the issue body. Not read: t421d_rare_contexts.py,
t421d2_rare_contexts_bar.py, t421a/t421b scripts, any T1457/T1459 work.

## What is recounted

ZL3b-n and IT2a-n (the reports' "ZL" and "IT"/"IT2a"). Rare glyphs g, x, b, j, lone c, lone h; the 20 commonest
units with 200 or more tokens; features unit before, unit after, word's place in the line; naive Bayes per common
unit; mean log-likelihood (LL) of a glyph's tokens under each unit; pooled bar (T421d) and per-nearest-unit bars
(T421d2) over planted slips; negative controls; page-bootstrap support.

## Blind-pass conventions (my guesses where the reports are silent; frozen here)

| # | Step | Blind-pass reading |
|---|---|---|
| 1 | Lines | P-type loci only (type letter after the position marker), pages `f<n>[rv]<d>*`; page language = `$L` of the page header (A or B) |
| 2 | Markup | `[a:b]` first reading; `{..}` letters kept; `<..>` tags removed; `<->` splits words; `.` and `,` split words |
| 3 | Words | a word counts only if it is `[a-z]+` after step 2 (anything with `?`, `@NNN;`, `'` is dropped, and it is not a neighbor) |
| 4 | Units | glyph tokens `cth\|ckh\|cph\|cfh\|ch\|sh\|[a-z]`; lone c / lone h = a `c` / `h` token |
| 5 | Place | first / middle / last word of the line; a one-word line is `first` |
| 6 | Features | before = previous unit or `^`; after = next unit or `$`; place; naive Bayes without class prior, add-1 smoothing over the values seen anywhere in that transcription |
| 7 | Common units | the 20 commonest unit types with 200 or more tokens, ties by name |
| 8 | Fit | each common unit's model is fit on all of its tokens; LL = mean over tokens of the summed three log conditionals |
| 9 | T421d controls | 200 draws in the target; mine 2,000. Each draw: pick one of the 20 units uniformly, sample n of its tokens without replacement (n = the glyph's count). Slip: LL under the source; named = source is the arg-max unit. Letter: the same sample's best LL over the other 19 units. Slip bar = 5th percentile of slip LL, letter bar = 95th percentile of letter best-other LL, linear interpolation. Pass = bar slip 5th > letter 95th and named >= 0.90 |
| 10 | T421d2 | c* = best unit for the glyph; slips = n tokens of c* (2,000 draws), bar = 5th percentile of LL_c*; negatives = n tokens of a random other unit, share under the bar; pass = named >= 0.90 and share >= 0.90; reading: LL_c*(glyph) < bar = not a slip of c*, >= bar = slip of c*, failed control = control-failed |
| 11 | Support | 2,000 page bootstraps (mine); a resample refits all 20 units and recounts the glyph's tokens; support = share with the same best unit |
| 12 | Rare glyph list | the six named glyphs in each transcription, scored where n >= 10 |

Seeds: `random.Random("t1467:<layout>:<glyph>:<role>")`, one stream per cell and role.

## Tolerances (written before any count)

Exact (must match the last printed digit): token counts and A/B splits; best-unit names and the three best LL;
the c* choice; before and after top-3 shares; the pass flag and reading of every cell; the verdict lines.

Draw-based (slip and letter means and percentiles, named shares, negatives' shares, closest-unit means, bootstrap
support): matches if |own - target| <= 4 * sqrt(SE_target^2 + SE_own^2) + half the last printed digit (0.005 for
two decimals).
- SE_own: mean = sd / sqrt(draws); share = sqrt(p(1-p)/draws); percentile at q = half the distance between the
  sorted draws at ranks N*q +/- 1.96*sqrt(N*q*(1-q)), divided by 1.96.
- SE_target = SE_own * sqrt(own draws / target draws) with target draws = 200 for controls and 1,000 for the
  bootstraps (re-set to the count the target's code ran once that code is read).
- A share at 0 or 1 or at the floor in either run takes both SE from the pooled value sqrt(pbar(1-pbar)/n), pbar =
  (hits_target + hits_own + 1)/(n_target + n_own + 2).

Deciding rows: every row of the T421d Controls table and the T421d Voynich table; every row of the T421d2 table
except the closest-unit LL; the two Verdict lines (T421d, T421d2).
Exploratory rows (checked, not deciding): the closest-unit values in the T421d2 table (the report's rule for
"closest" is unstated), the exploratory sentence of T421d (LL_c* vs slip-of-c* bar for x, c, h), the prose
claims on `b`, `q` under `s`, `m` under `r`.

Verdict: supported if every deciding value matches and the control outcomes and calls follow; refuted if one
fails under that reading, with a concrete case; undecided if a check cannot run. If the logged values need the
loader as it ran when the task was logged (braces deleted, before T796 kept the letters), judge under that and
report the committed loader beside it. Both brace readings run; the judged one is the one that reproduces the
exact rows.

## Checks before scoring

Toy corpus with known places (script `--toy`): a glyph planted as slips of one unit must be named by that unit,
and a glyph drawn from a different place profile must not pass the T421d2 control. Two runs byte-identical.
