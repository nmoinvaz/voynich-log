# T1412 plan: recount of T054's Voynich A and B rows

Sources read before this plan: results/t054.md, the T054 row in tasks.csv, F048 in findings.csv,
the issue, and the header of dl/ivtff/ZL3b-n.txt. No T054 code.

## Parse (blind first pass)

1. Input dl/ivtff/ZL3b-n.txt. A page header `<fX> <! ...>` gives Currier language $L. Pages without
   $L=A or $L=B are left out.
2. Every locus line `<fX.n,..>` is read, of all locus types, in file order.
3. `<->` and `<~>` separate words. All other `<...>` markup is removed.
4. `[a:b]` takes the first reading. Braces are removed and the letters inside kept (the letters
   deleted variant is computed too). Apostrophes are removed.
5. Words split on `.`, `,` and spaces. A word with any character outside a-z is dropped.
6. Glyph units: ckh, cth, cph, cfh, ch, sh, otherwise one letter.

## Count

- One stream per language, its pages joined in file order.
- A relative of a token is an earlier token whose type is at Levenshtein distance exactly 1 in glyph
  units (identical words do not count). Distance is the difference of positions to the nearest one.
  Lookback is not limited to the page.
- Share: tokens with distance 10 or less, over all tokens.
- Median: over tokens that have an earlier relative.
- Shuffle: words permuted inside each page, stream rebuilt. 5 draws (F048 says x5), mean share,
  fixed seed. A 200-draw mean is printed as a diagnostic and decides nothing.

## Tolerances

| Row | T054 | Kind | Tolerance |
|---|---:|---|---|
| A share | 23.1% | exact | prints as 23.1 |
| B share | 23.6% | exact | prints as 23.6 |
| A shuffled | 20.7% | draw | 4*sqrt(SE_t^2+SE_o^2) + 0.05 points |
| B shuffled | 20.8% | draw | same |
| A excess | +2.4 | draw | same |
| B excess | +2.8 | draw | same |

SE_o = sd of own draws / sqrt(own draws). SE_t = SE_o * sqrt(own draws / 5). The excess uses the
shuffled SE, the real share being exact. If the code turns out to run another draw count, that count
replaces 5 in both runs.

## Calls (deciding)

- A and B excess at least half of Timm's printed +4.2 (2.1 points).
- A and B excess above every printed language excess (largest +0.5).

Medians are computed and reported. Neither the report nor F048 prints one, so no median row can be
scored; this is noted as a text gap. Timm's and the languages' rows are taken as printed.

## Verdict

Deciding rows: the six rows above and the four calls. Supported if all match or hold under the
reviewed code's convention (taken after the blind pass is committed, each step listed in
unstated.csv). Refuted if one fails under that reading. Undecided if a check cannot run. If the
logged values reproduce only with the loader that deleted letters inside braces, judge under it and
report the committed loader's values beside them.
