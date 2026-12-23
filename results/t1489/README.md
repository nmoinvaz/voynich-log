# T1489: recount of T253 (page keywords and page style)

**Verdict: supported.** All 29 deciding values match under the fixed rule, with the committed loader
(letters inside {..} kept). The calls ("not content-like" in A and B) follow. The exploratory page
style rows also reproduce, with two ties between neighbouring features and one wording problem
(below).

## Deciding rows (checks.csv, loader `keep`: 29 of 29)

Counts match to the last digit. Each mean of shuffled counts sits inside its tolerance
(4 standard errors of the difference + half the last printed digit; SE target = own SE x sqrt(400/20)).

| Text | Pages (printed, own) | Keywords (printed, own) | Mean of shuffles, printed | Mean, own (400 draws) | SE target | Gap in SE | Excess printed | Excess own |
|---|---|---|---|---|---|---|---|---|
| Voynich A | 114, 114 | 29, 29 | 7.0 | 6.69 | 0.56 | -0.5 | 4.11 | 4.33 |
| Pliny herbal (A sizes) | 114, 114 | 19, 19 | 7.2 | 8.47 | 0.64 | +2.0 | 2.62 | 2.24 |
| Timm (A sizes) | 112, 112 | 75, 75 | 8.1 | 7.64 | 0.61 | -0.8 | 9.32 | 9.82 |
| Voynich B | 82, 82 | 40, 40 | 14.7 | 13.93 | 0.71 | -1.1 | 2.72 | 2.87 |
| Pliny herbal (B sizes) | 82, 82 | 71, 71 | 23.4 | 22.59 | 1.05 | -0.8 | 3.04 | 3.14 |
| Timm (B sizes) | 52, 52 | 119, 119 | 18.4 | 17.32 | 0.85 | -1.3 | 6.49 | 6.87 |

| Call | Voynich | Timm | Model (printed) | Rule result |
|---|---:|---:|---:|---|
| A | 4.33 | 9.82 | 1.80 | not content-like (matches) |
| B | 2.87 | 6.87 | 1.21 | not content-like (matches) |

Controls: Timm's excess is above the Voynich's in both layouts (9.82 > 4.33, 6.87 > 2.87). The
German hybrid rows were taken as printed and used only in the call. The call does not depend on
the draw noise: Timm is more than twice the Voynich in both layouts.

## Loader

| Loader | Keyword counts (A: Voynich, Pliny, Timm; B: same) | Matches |
|---|---|---|
| letters inside {..} kept (committed) | 29, 19, 75; 40, 71, 119 | all 6 |
| letters inside {..} deleted | 28, 18, 72; 41, 72, 122 | 0 of 6 |

The logged values come from the committed loader, so no separate logged-loader reading is needed.
(`checks.csv` carries both loaders; the `drop` rows fail 6 of 29 deciding values and are not the reading.)

## Exploratory rows (do not decide): 154 of 158 pass with loader `keep`

| Value | Printed | Own |
|---|---:|---:|
| Median overdispersion, Voynich A / B | 3.2 / 5.8 | 3.15 / 5.68 |
| Pliny A / B | 1.1 / 1.4 | 1.09 / 1.48 |
| Timm A / B | 3.2 / 5.0 | 3.16 / 4.77 |
| Pooled median, overdispersion / residual | 4.4 / 3.3 | 4.35 / 3.29 |
| Glyph e, overdispersion / residual | 12.5 / 9.5 | 12.48 / 9.52 |
| Glyph e explained by language, hand, section, quire | 29, 27, 39, 56% | 29, 27, 39, 56% |

All 22 table rows reproduce in overdispersion and residual (own SE tolerance), and all 88
explained shares (22 rows x language, hand, section, quire) match to the percent. The share
failures in checks.csv are `drop` rows only.

## Failing cases under `keep` (file:line)

1. `results/t253.md:45`, hypothesis wording row (not a number of T253): the task text says Pliny
   makes fewer keywords (19/7.2, 71/23.4). In B Pliny has 71, more than the Voynich's 40, and an
   excess of 3.04 against 2.72. T253 prints this itself and F253 says "B 2.7x vs Pliny 3.0x". The
   claim holds for A only. T253's content-like rule compares only Timm and the model, so the call
   is unaffected.
2. `results/t253_control.md:3`, most variable feature value, Voynich A, printed 11.6: my crude check
   (tolerance from the median's block sd) failed it at 11.04. With the block sd of that feature
   itself (exploratory row in checks.csv, `topfeat.txt`) 11.12 against 11.6 passes (tolerance 1.5).
3. `results/t253_control.md:7`, most variable feature name, Voynich B, printed glyph e: own top is
   glyph d (14.24 against glyph e 14.17 in the long run; block sd 0.43). The two are tied.
   The label glyph e is not stable across draws.
4. `results/t253.md:11`, top-22 order: same 22 features, but positions 7 to 21 differ (for example
   -ey, qo-, i and q swap). Neighbours differ by less than their noise.

## Open points in T253's text

- F254 and the T1489 row say the text medians use 50 permutations. t253_control.py runs 20; the
  pooled table runs 50. The tolerance used each script's real count.
- T253 does not say how glyph features are defined (share within the word, not count), how
  the variance is centred (each group's own mean) or the exact feature counts (14, 8, 6, 8, 8, 10, 1).
  Those steps are in unstated.csv. The blind pass without them got glyph e wrong
  (overdispersion 2.7 against 12.5).
- The Pliny A mean (8.47 against 7.2) is the largest gap, 2.0 standard errors of a 20-draw mean.
  It is inside the 4-SE tolerance, and the count (19) is exact.

## Files

- plan.md (tolerances, written before counting), unstated.csv, checks.csv, blind_keywords.txt,
  blind_style.txt, blind.sha256, final_keep.json, final_drop.json, topfeat.txt.
- scripts/t1489_load.py, t1489_keywords.py, t1489_style.py (blind); t1489_conv.py, t1489_final.py,
  t1489_checks.py, t1489_topfeat.py (final).

## Commands

Run from the voynich-log checkout with data in `dl` (python 3.13, standard library only):

```sh
nice -n 10 python3 -I -B scripts/t1489_final.py dl timm/timm_generated_text.txt results/t1489 keep
nice -n 10 python3 -I -B scripts/t1489_final.py dl timm/timm_generated_text.txt results/t1489 drop
nice -n 10 python3 -I -B scripts/t1489_topfeat.py dl > results/t1489/topfeat.txt
nice -n 10 python3 -I -B scripts/t1489_checks.py . results/t1489
```

The final runs were repeated at PYTHONHASHSEED 0 and 3: `cmp` found final_keep.json,
final_drop.json and checks.csv byte-identical. Random draws use string seeds (`1489:...`).
