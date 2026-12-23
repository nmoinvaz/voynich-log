# T1486 plan: independent recount of T299

Written before any count.

## What was read before this plan

results/t299.md, results/t287.md, the T299, T287 and T1486 rows, finding F301, issue #1089 and the
docstring at the top of scripts/t299_nest.py (usage line only). No t299, t287 or t300 code.

The two reports do not define D, the word loader, the tokenization, the sheet and half of a page,
the pooled p, or the Layfield-Davis orders. They also do not define the scribe.

## Blind pass (scripts/t1486_count.py)

1. Read dl/ivtff/ZL3b-n.txt. A page is a `<fNN..>` header with $Q (quire), $B (sheet number in
   the quire, 1 = outermost) and $L (language). Pages without $L are dropped.
2. Words: every locus. Drop `<...>` markup (`<->` breaks a word), take the first reading of
   `[a:b]`, keep the letters inside `{...}` (committed loader), split on `.`, `,` and spaces. A
   loader that deletes the `{...}` letters is run beside it.
3. A page needs 30 words.
4. A leaf is a folio number. On each sheet the lowest folio number is the first-half leaf; the
   others are second-half leaves.
5. Page pairs: first-half page on sheet s with second-half page on sheet t, s != t, same quire and
   language. A leaf pair is the two leaves. A stratum is (quire, language, s+t); only strata with
   two or more distances |s-t| are kept.
6. D (guess): chi-square homogeneity statistic of the two pages' letter counts divided by its
   degrees of freedom. A leaf pair's D is the mean over its page pairs.
7. Slope: sum (x - xbar)(y - ybar) / sum (x - xbar)^2, means taken within stratum.
8. p: 10,000 shuffles of leaf-pair D within strata, p = (1 + hits)/10,001; reverse p counts the
   lower tail.
9. Quire M seriation: sheet-to-sheet D is the mean over all page pairs of the two sheets. A path's
   cost is the sum over adjacent sheets; rank 1 + paths with smaller cost among the 60.
10. Scribe slopes are taken as printed in this pass, since the reports do not define the scribe.

## After the blind pass is pushed

Read the reviewed code, list each unstated step in unstated.csv and judge under its convention.
Rebuild the scribe streams with the generator modules the reviewed code calls (not t287_retune.py
or t299_nest.py, unless a module cannot be separated), with my own layout filling, D and
statistics. These control rows decide, because the call rests on them.

## Tolerances

* Stratum list, stratum count, leaf-pair and page-pair counts: exact.
* Voynich slopes: exact to three decimals.
* Permutation p: |T299 - recount| <= 4 sqrt(SE_t^2 + SE_o^2) + 0.00005, SE = sqrt(p(1-p)/n),
  n = the draws each code runs. Where either p is 0, 1 or the floor 1/(n+1), both SE come from
  pbar = (hits_t + hits_o + 1)/(n_t + n_o + 2).
* Scribe slopes: within 4 sqrt(2) SE + 0.0005, SE = sample standard deviation of my three seed
  slopes of that control (divided by sqrt(3) for the pooled row). Exact equality is also reported.
* Control gates (p < .05 per nest seed; two-sided pooled p >= .05 for binding and shuffled): the
  printed p must match as above and the gate outcome is then reported with its margin in SE.
* Set or dict order: hash seeds 0 to 4, judged by the spread.

## Deciding rows

Counts, all Voynich rows of the T299 table (slope, p, reverse p), all scribe rows, the control
outcomes and the call. Not deciding: quire M seriation ranks and paths, and the statement that the
Voynich slope lies below the nest-order seeds and inside the binding range.

## Decision rule (issue #1089)

supported if every deciding value matches and the control outcomes and the call follow; refuted if
one fails under the reviewed convention, with a concrete case; undecided if a check cannot run.
