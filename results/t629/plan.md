# T629 · What do two leaves of a sheet share?

## Fixed before scoring #238

Import the same load, sheets, analyse, D2 and MINW as T554. Keep the full-page eligibility rule
and the same sheets when measuring a band. Count types by Currier A and B separately, over the
whole paragraph text. Refit D2 features on each band's tokens. Drop empty pages and omit a sheet
if any of its four pages has no band tokens. Report sample sizes. Report whole-vocabulary mean
excess by Currier section and Davis hand, grouping sheets with several hands separately.

Band scores are distances fitted separately. They cannot add up to the full distance. Define a
band's share as its positive similarity excess, max(0, −mean excess), divided by the sum of these
four magnitudes. Report signs and raw scores too. This is a relative comparison of four band tests,
not a decomposition of variance. Treat no positive similarity as mixed.

Count a type on two leaves if those are exactly the two folio numbers containing it anywhere in the
loaded book, including small pages. For the page-distance prediction divide its unit weight equally
over occupied cross-leaf page pairs. Use T303's same-quire, same-language non-sheet page pairs,
nearest available distance and shorter-distance tie break. Sum predictions for the four cross pairs.
Hold this curve fixed. Shuffle second leaves among sheets within quire and language, keeping both
sides together. Recompute both count and prediction at each new pairing. Use 1,000 draws from
Random(629) per book. Compare the residual count against this shuffled residual distribution
with an inclusive upper tail and the observation included. Also show the raw shuffled count mean.

Call copied words if the two rare bands together account for at least half and partner-only types
exceed their distance prediction at p < .01. Otherwise call shared mix if the 50+ band accounts for
at least half, else mixed. These labels describe the rule, without establishing how a page was made.

## Controls

First check a tiny example with repeated sides and a third leaf disqualifying a word. Reproduce the
whole-vocabulary manuscript score of −12.12 to two decimals. Use T303's five shuffled loose-sheet
self-copy texts (seeds 21–25). Check their full scores against results/t303.md to two decimals.
Require a copied-words call on the majority of these five books. If a control fails, report it and
do not score the manuscript beyond its baseline. Keep a mutation that breaks the tiny example.
