# T1676 plan: which scribe-process questions can decide, from counts alone?

Issue #1279. A power census. Written and pushed before any forecast.

No outcome value is computed on any transcription: no D, no O minus E, no gap, no correlation of real
twin choices. The script reads each twin word as "a token of twin t" and drops which form it was. All
form labels are synthetic.

## What has been seen

The published values used as plant sizes or rates: T1663's mean cell count `V` and mean z² per pair,
T1607's pooled twin counts and `GC2a` D per pair, T1652's pooled q-after-sh and q-after-ch counts.
T1671's report (29 cells, forecast 226 of 1,000). Nothing from T1678.

## Common rules

* `IT2a`, T1607's loader, T1663's mid-line tokens and T1607's `GC2a` twins. (c) uses T1652's `IT2a`
  twins and its token rule.
* Synthetic label: A with the odds of the twin's pooled share in T1607's `pairs.json`, shifted in
  log-odds by a lean per page and pair, normal with sd `tau`. `tau² = (mean z² - 1) / mean V` of
  T1663's cells of that pair.
* Strata and `E`, `V` as T1663, from each copy's own labels.
* 1,000 copies per value, seed 1676. A pass is p below .01.
* Decidable: 97% or more of planted copies pass at the stated plant.
* Control: the same code on copies without the planted effect. A pass share above .02 is flagged and
  the row is called unreliable.
* The plant for 97% is found by bisection with 500 copies.

## Candidates

| Id | Unit and statistic | Null | Plant |
|---|---|---|---|
| a | Sheet with all 4 pages (no foldouts). Sum of products of the two pages' shrunk lean estimates, over pairs, for the two pairs on one side | The 3 matchings of a sheet's 4 pages (side, leaf, cross), drawn per sheet, 1,999 draws | Lean variance split: half to the side, half to the page |
| b | Page x pair with label twin tokens and text tokens. Sum of text lean estimate x label `O - E` | Label redeal within stratum, exact variance, normal, one-sided | Labels take the page's text lean |
| c | Page with sh and ch tokens that have a next word. Sum over pages of `(y - E)² / V`, conditional on page margins at T1652's pooled odds ratio | Exact page moments, gamma tail | Gap after sh normal about the pooled gap, sd .10 |
| d | Mid-line twin tokens in paragraph-final lines under 70% of the median glyph length, against other lines at 70% or more. Full D minus short D, pooled over pairs by inverse variance | Permutation variance, normal, one-sided | Short D is .5 x full D; full D is T1607's `GC2a` D |
| e | Quire x language block with the outer sheet (lowest folio) and another sheet. Weighted page lean, outer minus block mean, summed by pair; sum of squared standard scores over pairs | Which sheet of the block is outer, 1,999 draws | Outer pages +.3 log-odds, one random sign per pair |
| f | As e, hands from `$H`, block = quire with two or more hands; contrast = each other hand against the lowest hand number, by hand pair and twin pair | Hands permuted among the sheets of the quire, 1,999 draws | Other hand +.3 log-odds, one random sign per hand pair and twin pair |
| f2 | f with block = quire x language | as f | as f |
| g | Paragraph x pair cell, strata language, pair, twin, fifth, page; `V` at least .5; mean z² (T1678) | Redeal within stratum | ±.6 log-odds per paragraph |

For (g), `V` depends on the page margins, so 10 synthetic label sets are drawn. Each gets 2,000
redeals and 200 planted copies. The forecast is the mean share, with the lowest and highest.

## Choices and assumptions

* Label twin tokens take the mid-line pooled shares. Labels may be more lopsided, which lowers power,
  so (b) is also run with every share pushed to 90/10.
* "Differs" in (e) and (f) is a shift in one direction across quires. A second row lets each block
  take its own sign (sum of squared block contrasts).
* Sheets come from `$Q` and `$B` in `IT2a`'s page headers.
* Forecasts assume the statistic above. Another statistic may have a different power.
