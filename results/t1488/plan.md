# T1488 · Recount of partner leaves

Base fcb1399ed10ade881a82dc77a4119a546415d076. I wrote neither T292 nor
T301. Sources before this plan are #1091, results/t301.md,
results/t292.md, tasks.csv:288,293,302 and findings.csv:304. I have
seen T300 and its dependencies during T1482. I remember the ZL loader,
sheet conventions, D and stream design. I use that memory explicitly
below. No old code or imports will be opened or used in the blind pass.
Push the plan first. Commit toy checks before scores and commit blind
results before review.

## Frozen T301 targets

Expect 34 complete outer sheets and d2 scaled by 1000.

| Text | Subset | Sheets | Cross-leaf d2 | Predicted from binding distance | Mean binding distance (pages) | Excess (95% CI) | Sheets below prediction | Same-leaf excess at distance 1 |
|---|---|---:|---:|---:|---:|---|---:|---:|
| Voynich | A+B | 30 | 16.65 | 28.76 | 10.5 | -12.12 (-16.59 to -7.72) | 25/30 | -6.56 |
| Voynich | A | 18 | 18.07 | 32.73 | 9.7 | -14.66 (-20.49 to -8.86) | 16/18 | -7.67 |
| Voynich | B | 12 | 14.51 | 22.82 | 11.7 | -8.31 (-14.55 to -1.52) | 9/12 | -4.89 |
| Timm, loose sheets written straight through (control) | A+B | 30 | 30.19 | 41.02 | 10.5 | -10.83 (-18.13 to -3.79) | 20/30 | -16.42 |
| Timm, loose sheets written straight through (control) | A | 18 | 27.97 | 39.86 | 9.7 | -11.89 (-22.05 to -2.07) | 14/18 | -17.17 |
| Timm, loose sheets written straight through (control) | B | 12 | 33.51 | 42.76 | 11.7 | -9.25 (-20.35 to +0.66) | 6/12 | -15.29 |
| Timm, binding order (control) | A+B | 30 | 47.85 | 47.75 | 10.5 | +0.11 (-6.70 to +7.58) | 17/30 | +1.47 |
| Timm, binding order (control) | A | 18 | 49.50 | 48.01 | 9.7 | +1.49 (-6.85 to +10.41) | 9/18 | +2.83 |
| Timm, binding order (control) | B | 12 | 45.37 | 47.35 | 11.7 | -1.98 (-12.58 to +8.78) | 8/12 | -0.57 |
| Scribe seed 21, loose sheets written straight through (control) | A+B | 30 | 22.67 | 35.76 | 10.5 | -13.09 (-20.42 to -5.81) | 23/30 | -14.52 |
| Scribe seed 21, loose sheets written straight through (control) | A | 18 | 21.70 | 36.05 | 9.7 | -14.35 (-25.21 to -4.06) | 14/18 | -12.57 |
| Scribe seed 21, loose sheets written straight through (control) | B | 12 | 24.12 | 35.32 | 11.7 | -11.20 (-20.14 to -0.95) | 9/12 | -17.45 |
| Scribe seed 21, binding order (control) | A+B | 30 | 40.86 | 43.05 | 10.5 | -2.20 (-6.50 to +1.87) | 18/30 | -1.15 |
| Scribe seed 21, binding order (control) | A | 18 | 39.47 | 39.88 | 9.7 | -0.40 (-4.80 to +3.63) | 10/18 | +1.04 |
| Scribe seed 21, binding order (control) | B | 12 | 42.93 | 47.82 | 11.7 | -4.89 (-12.72 to +3.05) | 8/12 | -4.45 |
| Scribe seed 22, loose sheets written straight through (control) | A+B | 30 | 22.94 | 37.18 | 10.5 | -14.24 (-23.33 to -6.12) | 22/30 | -18.20 |
| Scribe seed 22, loose sheets written straight through (control) | A | 18 | 19.94 | 37.02 | 9.7 | -17.08 (-31.03 to -4.60) | 13/18 | -15.47 |
| Scribe seed 22, loose sheets written straight through (control) | B | 12 | 27.44 | 37.43 | 11.7 | -9.99 (-18.41 to -1.63) | 9/12 | -22.29 |
| Scribe seed 22, binding order (control) | A+B | 30 | 46.28 | 45.40 | 10.5 | +0.88 (-3.26 to +5.06) | 13/30 | +3.85 |
| Scribe seed 22, binding order (control) | A | 18 | 45.21 | 44.35 | 9.7 | +0.86 (-3.21 to +5.03) | 7/18 | +0.41 |
| Scribe seed 22, binding order (control) | B | 12 | 47.88 | 46.97 | 11.7 | +0.91 (-7.23 to +10.01) | 6/12 | +9.02 |
| Scribe seed 23, loose sheets written straight through (control) | A+B | 30 | 25.81 | 35.74 | 10.5 | -9.93 (-15.39 to -3.97) | 23/30 | -21.23 |
| Scribe seed 23, loose sheets written straight through (control) | A | 18 | 29.93 | 37.74 | 9.7 | -7.81 (-15.98 to +1.33) | 12/18 | -22.47 |
| Scribe seed 23, loose sheets written straight through (control) | B | 12 | 19.64 | 32.75 | 11.7 | -13.11 (-18.93 to -7.74) | 11/12 | -19.38 |
| Scribe seed 23, binding order (control) | A+B | 30 | 46.63 | 42.75 | 10.5 | +3.88 (-1.91 to +10.16) | 11/30 | +1.56 |
| Scribe seed 23, binding order (control) | A | 18 | 51.60 | 43.90 | 9.7 | +7.70 (-1.38 to +17.26) | 6/18 | -0.33 |
| Scribe seed 23, binding order (control) | B | 12 | 39.19 | 41.03 | 11.7 | -1.85 (-8.46 to +4.82) | 5/12 | +4.40 |

Repeated targets in results/t301.md:33–35 and F303 are also checked.

| Record | Values |
|---|---|
| Scribe loose upper limits | −5.81, −6.12, −3.97 |
| Scribe binding intervals | −6.50 to +1.87, −3.26 to +5.06, −1.91 to +10.16 |
| Timm loose upper, binding interval | −3.79, −6.70 to +7.58 |
| Combined decision | −12.12, −16.59 to −7.72, controls pass, robust, exploratory |
| F303 main | −12.1, −16.6 to −7.7, 25/30, A −14.7, B −8.3 |
| F303 simulated range and binding | −9.9 to −14.2, −2.2, +0.9, +3.9 |
| F303 detail | −12.12, −16.59 to −7.72, A −14.66, B −8.31, Timm −10.83 and +0.11 |

## Blind choices

* Use DATA/ivtff/ZL3b-n.txt, numbered P loci, first bracket choices,
  dots, commas and drawing breaks as separators. Strip tags and retain
  brace contents. Keep lowercase words and group compound glyphs
  cth, ckh, cph, cfh, ch and sh. Pool panels by folio side, taking
  the first header. Use Q for quire, B for sheet, P for page position,
  F a–f and u–z for halves. Keep complete four-side single-language
  A or B sheets with at least 30 words per side. Exclude adjacent
  inner leaves by P. Compare first recto and verso to second recto
  and verso in all four combinations.
* Following my recollection of T300, select frequent features within
  language over eligible pages. Use 14 glyph fractions, 8 starts,
  6 ends, 8 starting and 8 ending pairs, 10 whole words and length.
  Divide squared differences of means by combined population variance
  times (1/n + 1/m), skip variance at most 1e-12, average and
  transform by the reported d2 rule. Average page pairs within sheet.
* The curve is unspecified. Provisionally regress d2 on absolute
  binding distance using same-quire and language pairs from different
  qualifying sheets. Require variation and omit unsupported sheets.
  Compare observed minus predicted, equally weighting sheets.
  Record negative counts, binding gaps and same-leaf residuals.
  Bootstrap fixed sheet residuals with replacement 2000 times,
  seed 1488 per subset. Take empirical .025 and .975 quantiles.
* Fill qualifying pages from the supplied Timm stream in binding
  order or by quire, sheet, first recto, first verso, second recto,
  second verso. Score controls first. The T287 row describes a
  search without the fitted generator. Carry scribe controls as
  printed in the blind pass under #1091. After review rebuild them
  if specified, documenting any reuse of the T1482 implementation.
  Do not interpret a failed calibration as evidence about the book.

## Comparison rule

The heading, A+B rows and F303 claims including the A and B
manuscript excesses and their ordering decide. Score all numeric
cells separately. Language splits beyond those claims and the
same-leaf reference are exploratory and do not decide. The robustness
check itself remains exploratory. Exact counts include each numerator,
denominator, sheet count and any reported pair count. Check seed IDs
and fixed settings exactly. Require deterministic values to round
to their printed precision. Half units are .005 for two decimals
and .05 for one. Check the combined loose intervals below zero and
binding intervals containing zero separately for Timm and each
scribe seed. Only after passing controls does a negative upper
manuscript limit support robustness. An interval spanning zero
fails the robustness test. Report any opposite direction.

For every draw-based value add 4 hypot(SE_target, SE_own) to the
half unit. Use the actual code draw counts after review. Absent a
reported target SE take SE_own times sqrt(n_own/n_target). For
bootstrap endpoints use the empirical quantile spacing at p plus
and minus sqrt(p(1-p)/n), half the difference as one SE. For
simulated point measures use the sample SD across the three seeds
of the same order and subset as one-stream SE, divided by sqrt(k)
for an average over k seeds. Endpoints use bootstrap error conditional
on that stream. For permutation means use sample SD over sqrt(n).
For rates use sqrt(p(1-p)/n). If either rate is zero, one or
1/(n+1), use (both hit counts summed + 1)/(both draw counts
summed + 2) for both rates. Counts stay exact. Apply the same
endpoint uncertainty to a gate changed by a draw. Flag such a
crossing and distinguish a compatible reported gate from a
resolved reversal beyond tolerance. Report exact rounded agreement
alongside these tests.

Check order sensitivity over hash seeds 0–4 if relevant and judge
distance to that range. Compare retained and deleted brace readings.
If the historical loader alone recovers the logged figures, judge
under it and show the committed reading beside it. Follow reviewed
conventions where silent and record effects. Supported if all deciding
rows, gates and call agree, refuted on a deciding failure with a
concrete case, undecided if a required check cannot run. Use only
the standard library at niceness 10 with at most two processes.
Require verification exit zero, mutation exit one and byte-identical
reruns.
