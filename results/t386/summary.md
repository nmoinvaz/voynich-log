# T386: a physician-astrologer's habits, four tests

Each test's rule was posted on nmoinvaz/voynich-log#30 before the Voynich was scored. ZL3b-n primary, IT2a-n replication. Files beside this one hold the full tables.

| # | Question | Rule | Controls | ZL | IT2a | Verdict |
|---|---|---|---|---|---|---|
| 9 | Does the line-above echo come in copied runs (copying his own draft) or as single words (glancing up)? | K = run continuation with the line above minus two lines above; supported if CI > 0 and K >= midpoint of planted single words and planted runs; refuted if CI upper < midpoint | Runs and single words planted at the Voynich's own lag-1 word excess, on the line-shuffled Voynich and Latin/German Bible: pass (runs +.113, singles +.004) | K -.006 (CI -.018 to +.005), midpoint +.059 | K -.005 (CI -.016 to +.006), midpoint +.058 | refuted |
| 1 | Do herbal page heads hold a small closed set of units (Galen degrees), with homophones and adapted ends allowed? | T = top-16 unit excess in the first 12 words over the page's other 12-word blocks; D = herbal page heads minus max(second-paragraph heads, other sections' heads); supported if z >= 4 and D >= half the planted excess; refuted if D <= a quarter or z < 2 | Formula planted in Pliny poured into the herbal layout (z 55-71), Bible chunks z 2.6/0.4: pass in v2. v1 control-failed (Bible z 4.8, biased null) | core z 2.4, D -.14 (bar +1.31); whole z 2.0, D -.06 | core z 2.2, D -.14; whole z 1.7, D -.09 | refuted |
| 7 | Are A and B one language under two glyph keys? | g = (best glyph-map overlap - identity - search lift) / (same-language ceiling - identity); >= .6 supported, <= .3 refuted | Re-keyed Pliny and re-keyed herbal A recovered g = 1.00; Latin to Italian/German .18/.21: pass | mean g .01 (best maps touch only rare glyphs: cth, ckh, p, m) | mean g .02 | refuted |
| 4 | Does a 7-member set cycle through the B, S, A, C, Z text (planet days)? | Best directed 7-cycle of asymmetric line-to-line succession vs lines permuted within page and line kind; z >= 3 supported, < 2 in both modes refuted | 16 planted cycles found 10/10 (z 15-22); 8 cycles z 1-3 (power edge); Latin Bible z .2-2.4: pass | whole z -1.3, core 0.0 | whole z -0.9, core 0.4 | refuted (cycles of >= 16 repeats, members <= 4 lines apart) |

## Exploratory follow-ups (no decision rule)

- **A and B differ in their cores, not their end conventions.** Herbal A vs B overlap is .53 of the same-language ceiling for whole words and .57 for cores (both ends cut); IT2a .53 and .58. Latin vs Italian climbs from .12 to .33 as the ends are cut. File: `ab_ends_zl.md`, `ab_ends_it.md`.
- **No two-word dittography.** "a b a b" inside a line: 5 in ZL against 2.3 expected (z 1.8; IT2a 5 vs 2.0); the last two words of a line repeated at the next line's start: 1 against 0.7 in both. Planting each at 1% of lines gives 40-44 and 28-31. File: `abab_zl.md`, `abab_it.md`.
- Run share of the lag-1 echo (test 9), upper CI bound: .007 (ZL), .019 (IT2a) of what all-runs copying would give.
