# T1141 plan: independent recount of T406 (issue #744)

Frozen before any count. Runner: surface-laptop-4, Python 3.10.0 standard library, one process at
below-normal priority. Solver commit (`git log -1 --format=%h -- solver` on origin/main 1483b259):
73d38a1c. Not built: the task is stdlib only and reads no solver output.

## Inputs read

Only: `results/t406/t406.md`, the T406 row of `tasks.csv` (the plan) and finding F430 in
`findings.csv`. T406's scripts are not read or imported until my counts are committed.
Data: `dl/ivtff/ZL3b-n.txt` and `dl/ivtff/IT2a-n.txt`.

T406 plan, as I read it:

- Classes by the left word's last symbol: N = symbols that end < 20% of their 2+ symbol words,
  C = the rest.
- Pairs: in-line adjacent words, no drawing gap between them.
- Joined = the two words written together make a type used at least twice.
- Null: right words permuted within page and class, 500 draws.
- Rows: ZL and IT2a, each as A+B, A and B; columns N symbols, class, pairs, joined, null, excess, z.
- Out of scope: the two Latin control rows. The plan does not say which Latin text, how it is poured
  into the lines or how words are cut, so they cannot be rebuilt from it. They do not enter the
  verdict.

Published targets are in `published.csv` (12 Voynich rows plus 6 N-symbol strings, parsed from
t406.md by a one-off read, no counting). F430 and the issue add four ratios to chance: ZL C 2.14,
IT2a C 2.13, ZL N 1.35, IT2a N 1.24.

## Blind parse conventions (my guesses; the unstated-steps table lists each one)

| Step | Blind choice |
|---|---|
| Pages | every `<fNN>` header with `$L=A` or `$L=B` (ZL3b `fRos` included); A+B is both |
| Lines | loci whose type letter is `P` (any `P*`); labels (L, R, C) excluded |
| Comments and tags | `<!...>` removed first; `<%>`, `<$>` and other `<...>` except `<->` removed |
| Drawing gap | `<->` ends the run of adjacent words |
| Alternates | `[a:b]` takes `a`; `{x}` keeps its letters; `'` dropped; `@NNN;` is one unit |
| Words | split on `.` and `,`; trailing `-` or `=` stripped; empty pieces dropped |
| Unreadable | a word holding `?` is not a word and breaks adjacency |
| Symbols | tokens `cth\|ckh\|cph\|cfh\|ch\|sh\|` then single characters; a word with any non-letter unit is not tokenised and is skipped |
| N set | per row: symbol s is N if (words of 2+ symbols ending in s) / (words of 2+ symbols holding s) < 0.20 |
| Class of a pair | N if the left word's last symbol is in the row's N set, else C |
| Pair | two adjacent readable words in one line with no `<->` between |
| Type use | count of each readable word over all lines in the row's text (P lines of its pages); used >= 2 |
| Joined | left + right (as strings) has type use >= 2 |
| Null group | (page, class); right words of the group's pairs shuffled among its pairs |
| Draws | 500 per row, `random.Random("t1141:<text>:<lang>")`, groups in sorted order |
| Null mean, sd | mean and sample sd (n-1) of the 500 draw rates; excess = joined - null; z = excess / sd |

An exact null (mean and variance of the permutation statistic by the Hoeffding formula, per group)
is computed and reported beside the sampled one. It is not judged.

## Tolerances (Monte Carlo errors from my own 500 draws of that row)

Let `se` = sd / sqrt(500), the standard error of the null mean. Published digits are rounded, so each
tolerance adds half a unit of the printed digit.

| Value | Match if |
|---|---|
| Pairs | exactly equal |
| Joined | exact count k with format(k/pairs, ".4f") equal to the printed rate (the printed rate cannot pin k when pairs > 10000; recorded) |
| N symbols | string equal to the printed one |
| Null | abs(mine - printed) <= 3 se + 0.00005 |
| Excess | abs(mine - printed) <= 3 se + 0.00005 |
| z | abs(mine - printed) <= 3 se_z + 0.05, se_z = sqrt(1/500 + z^2 / (2 * 499)) |
| Ratio to chance (joined / null) | abs(mine - printed ratio) <= 3 se_r + rounding, se_r = ratio * se / null, rounding = (ratio * 0.00005 + 0.00005) / null; for the four issue ratios against their 2-decimal value: <= 3 se_r + 0.005 |

Printed ratio = printed joined / printed null.

## Verdict

- supported: every pairs value, every joined value, every N-symbol string and every ratio (12 rows)
  matches, and the four issue ratios match.
- refuted: any of those fails after the unstated steps are settled; the checks.csv row gives the
  file:line of the case.
- undecided: a check cannot run.
- Null, excess and z are judged on the same tolerances and listed, but a miss there is reported as a
  disagreement and does not by itself decide the verdict.

Convention toggles run after the blind pass change `unstated.csv`, not this plan. Any convention
adopted from T406's code is listed in the README as fitted, not as independent confirmation.

## Files

- `scripts/t1141_recount.py DL OUT`: reader, pairs, classes, join test, sampled and exact nulls
- `scripts/t1141_compare.py DL OUT`: compares with `published.csv`, writes `checks.csv`
- `results/t1141/{plan.md,published.csv,checks.csv,unstated.csv,README.md}`

Runtime budget: 500 draws x 12 rows of 1,600 to 29,000 pairs each, a few minutes in one process.
