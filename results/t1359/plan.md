# T1359 plan: recount of T292 (manuscript rows only)

Written before any count. Sources read: results/t292.md, task rows T282, T292 and T1359, findings
F284 and F294, issue 962, and the IVTFF page headers and locus lines of ZL3b-n.txt.

## Parse (blind pass)

1. Text: dl/ivtff/ZL3b-n.txt. Page header `<fX> <! $Q= $B= $F= $L= ...>`.
2. Paragraph loci: locus type code starts with P (`@P0`, `+P0`, `*P0`, `=Pt`, ...).
3. Words: drop `<!...>` comments and `<...>` marks (`<->` separates words); `[a:b]` takes a;
   braces removed; `@nnn;` kept as one unknown sign; split on `.`, `,` and spaces; drop words
   holding `?` or an `@` code; lower case.
4. Page = leaf number + side (r or v). Foldout panels (r1, r2, v1, v2) merge into one side.
   Pages without a $F (fRos) are left out of sheets.
5. Sheet = ($Q, $B). $F a-f is the first leaf, u-z the second. Keep a sheet if it has all four
   pages (r, v of both leaves), each with 30 or more paragraph words and the same $L (A or B).
   The innermost sheet of a quire is the one with the highest $B among all its headers.
6. Binding distance: difference of positions in the quire's list of extant leaf sides, in file order.
7. D (guess; the features of T253 are not in the sources read): binary word features over EVA
   letters (first letter is c, last letter is c, contains c), kept if the share of the language's
   paragraph word tokens is between 5% and 95%. D = mean over features of
   (p1 - p2)^2 / (p (1 - p) (1/n1 + 1/n2)), p the pooled share; a feature with p 0 or 1 is skipped.
8. Curve: per quire, mean D by distance over pairs of pages of the focal sheet's language with 30
   or more words, neither page on the focal sheet. An absent distance takes the mean at the
   nearest present distance (both sides if tied).
9. Sheet excess = mean over the four cross-leaf pairs of D minus curve(distance).
   Table columns are means over sheets: D, predicted, distance, excess, and same-leaf excess
   (two recto-verso pairs, D minus curve(1)). "Below" counts sheets with excess < 0.
10. Bootstrap: 2,000 resamples of sheets with replacement, random.Random(1359), percentile bounds
    (sorted values at index 50 and 1949), separately for A+B, A and B.

## Tolerances

| Value | Match rule |
|---|---|
| sheet counts, sheets below prediction | exact |
| D, predicted, distance, excess, same-leaf excess | exact at the printed digits |
| bootstrap bounds | within 4 sqrt(2) SE_own + 0.005 |

SE_own is the standard deviation of that bound over 200 further bootstraps of 2,000 draws
(seeds 1 to 200) on the recounted sheet values. SE_target = SE_own (both use 2,000 draws).

## Deciding rows

* The three Voynich rows of results/t292.md: sheets, D, predicted, distance, excess, two bounds,
  below, same-leaf excess.
* The same numbers as repeated in F294 (manuscript only).
* The call: A+B excess bound entirely below 0 means supported.

Not deciding: the sheet count in the report heading. Out of scope: all Timm rows and values.

## Decision

supported if every deciding value matches and the call follows; refuted if one fails under the
reviewed code's conventions, with the concrete case; undecided if a check cannot run.
The blind pass is scored first and kept. Then T292's and T282's code is read, each unstated step
is listed in unstated.csv, and the verdict is taken under the code's conventions.

## Addendum, written after the first run stopped

The first run stopped at a sheet whose curve had no pair: its quire holds no other pages of its
language. No D, excess or bound had been printed; the page inventory by sheet had been listed.
Added step: a sheet with an empty curve is left out. Nothing else changes.
