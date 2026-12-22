# T784 report: do adjacent paragraphs on a page match in size? (exploratory)

Plan hash: `8f7e2243673870a1dd8284b0c2f1aa86040bf3d032afe6088c660f27faa718fa`. Plan, counts and both bases' gates were committed before any observed count.

## Calls

| Reading | Call |
|---|---|
| ZL3b | **page scale** |
| IT2a | **page scale** |

## Counts

| Reading | Cell | Pages | Pairs | Pairs two apart | Strata | Base 1 pools (pages alone) | Base 2 pools (pages alone) |
|---|---|---|---|---|---|---|---|
| ZL3b | pooled | 131 | 251 | 120 | 11 | 11 (2) | 34 (10) |
| ZL3b | 1/A | 80 | 115 | 35 | 3 | 3 (1) | 12 (2) |
| ZL3b | 2/B | 40 | 115 | 75 | 4 | 4 (0) | 16 (6) |
| IT2a | pooled | 136 | 282 | 146 | 11 | 11 (2) | 35 (11) |
| IT2a | 1/A | 82 | 132 | 50 | 3 | 3 (1) | 12 (2) |
| IT2a | 2/B | 42 | 126 | 84 | 4 | 4 (0) | 17 (7) |

## Gate: planted at q .15 against the 95th percentile of 20 bases (16 of 20 needed)

| Reading | Base | Cell | Pairs | Bar | Null mean | Planted median | Detected | Gate |
|---|---|---|---|---|---|---|---|---|
| ZL3b | 2 | pooled | 251 | 43.5 | 38.0 | 72 | 20/20 | pass |
| ZL3b | 2 | 1/A | 115 | 30.0 | 23.6 | 38 | 16/20 | pass |
| ZL3b | 2 | 2/B | 115 | 14.2 | 11.2 | 26 | 20/20 | pass |
| ZL3b | 1 | pooled | 251 | 37.5 | 30.9 | 65 | 20/20 | pass |
| ZL3b | 1 | 1/A | 115 | 23.2 | 17.2 | 32 | 19/20 | pass |
| ZL3b | 1 | 2/B | 115 | 17.0 | 11.6 | 26 | 19/20 | pass |
| IT2a | 2 | pooled | 282 | 51.1 | 41.8 | 80 | 20/20 | pass |
| IT2a | 2 | 1/A | 132 | 29.0 | 23.4 | 39 | 20/20 | pass |
| IT2a | 2 | 2/B | 126 | 17.0 | 13.7 | 32 | 20/20 | pass |
| IT2a | 1 | pooled | 282 | 44.0 | 33.3 | 69 | 20/20 | pass |
| IT2a | 1 | 1/A | 132 | 21.0 | 17.2 | 35 | 20/20 | pass |
| IT2a | 1 | 2/B | 126 | 20.0 | 13.0 | 29 | 18/20 | pass |

## Observed adjacent pairs with equal line counts

| Reading | Cell | Base | Pairs | Equal pairs | Null mean | Bar (95th pct) | Excess over null mean | Against the bar |
|---|---|---|---|---|---|---|---|---|
| ZL3b | pooled | base 1 | 251 | 43 | 30.9 | 37.5 | +12.1 | present |
| ZL3b | pooled | base 2 | 251 | 43 | 38.0 | 43.5 | +5.0 | not present |
| ZL3b | 1/A | base 1 | 115 | 29 | 17.2 | 23.2 | +11.8 | present |
| ZL3b | 1/A | base 2 | 115 | 29 | 23.6 | 30.0 | +5.4 | not present |
| ZL3b | 2/B | base 1 | 115 | 14 | 11.6 | 17.0 | +2.4 | not present |
| ZL3b | 2/B | base 2 | 115 | 14 | 11.2 | 14.2 | +2.8 | not present |
| IT2a | pooled | base 1 | 282 | 46 | 33.3 | 44.0 | +12.7 | present |
| IT2a | pooled | base 2 | 282 | 46 | 41.8 | 51.1 | +4.2 | not present |
| IT2a | 1/A | base 1 | 132 | 28 | 17.2 | 21.0 | +10.8 | present |
| IT2a | 1/A | base 2 | 132 | 28 | 23.4 | 29.0 | +4.6 | not present |
| IT2a | 2/B | base 1 | 126 | 18 | 13.0 | 20.0 | +5.0 | not present |
| IT2a | 2/B | base 2 | 126 | 18 | 13.7 | 17.0 | +4.3 | present |

## Beside: paragraphs two apart on a page (no plant, no gate)

| Reading | Cell | Base | Pairs two apart | Equal pairs | Bar (95th pct) | Against the bar |
|---|---|---|---|---|---|---|
| ZL3b | pooled | base 1 | 120 | 22 | 19.2 | above |
| ZL3b | pooled | base 2 | 120 | 22 | 20.1 | above |
| ZL3b | 1/A | base 1 | 35 | 11 | 9.1 | above |
| ZL3b | 1/A | base 2 | 35 | 11 | 8.1 | above |
| ZL3b | 2/B | base 1 | 75 | 8 | 10.1 | below |
| ZL3b | 2/B | base 2 | 75 | 8 | 13.1 | below |
| IT2a | pooled | base 1 | 146 | 25 | 26.1 | below |
| IT2a | pooled | base 2 | 146 | 25 | 23.2 | above |
| IT2a | 1/A | base 1 | 50 | 15 | 10.2 | above |
| IT2a | 1/A | base 2 | 50 | 15 | 11.1 | above |
| IT2a | 2/B | base 1 | 84 | 7 | 11.0 | below |
| IT2a | 2/B | base 2 | 84 | 7 | 16.2 | below |

## Notes

* Both readings give **page scale**: pooled and hand 1 A are present under base 1 (+12.1 and +11.8 over the null mean in ZL3b, +12.7 and +10.8 in IT2a) and not under base 2 (+5.0 and +5.4, +4.2 and +4.6). Hand 2 B is not present under base 1 in either reading.
* ZL3b pooled under base 2 misses its bar by 0.45 (43 against 43.45). The bar is the 95th percentile of 20 bases, a coarse cut. The call follows the rule. The excess over the base 2 mean is positive in every cell (+2.8 to +5.4), so a smaller planned-block effect than the planted q .15 is not excluded. The gate says only that q .15 would have shown.
* IT2a hand 2 B is present under base 2 only (18 against 17.0). By the call order it is not a call.
* Base 2 leaves a page alone in its (stratum, bin) with its own sizes: 10 of 131 pooled pages in ZL3b and 11 of 136 in IT2a. That makes base 2 slightly conservative. ZL3b hand 1 A base 2 passed the gate at the edge (16 of 20).
* Pairs two apart (the only dose check): above the bar under both bases in ZL3b pooled and hand 1 A and in IT2a hand 1 A, below in hand 2 B in both readings, and mixed in IT2a pooled. It does not separate planned blocks from page scale.
* The registered counts (43 of 251 pairs, 46 of 282) are far below the unstratified count seen before the rule was fixed (111 of 530). Quire 20 and section clustering carried most of that.
* Pairs are 251 (ZL3b) and 282 (IT2a), not the 268 and 300 of the proposal: the fixed rule drops pages with `$H=@` or no `$L`.
* Scaled bars proved lenient in T719 and T720 (Bibles clear them). No Bible control applies to a layout count with no text.

