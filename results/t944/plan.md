# T944: does an independent recount reproduce T938's frequency-spelling link?

## Hypothesis

T938's four rank correlations of type count with glyph-chain spelling score (ZL3b .635 and .631, IT2a .638
and .634 in EVA and run units; se .007 to .008) follow from its stated rule, recomputed without its code.

## Rule under review (results/t938/plan.md and README.md only)

P loci of A and B pages, gaps and commas as spaces. Each word type is scored by mean log probability per
glyph (end included) under a glyph trigram chain with backoff, trained on the other types only (10 folds,
each type scored once). rho = rank correlation of count with score within each length with 20 or more types,
pooled by type count. se from 200 bootstraps of types. Call high if rho - 2se > .45.

## Order of work

1. This plan, hashed (plan.sha256), before any count.
2. Controls with my own code: (a) a Latin Bible stretch of ZL3b's token count must read low (rho < .45;
   T938 reports .07 to .34 for natural text); (b) a chain text drawn word by word from my chain trained on
   ZL3b types, same token count, must read high (T938 reports .59 to .62). If either fails I report
   control-failed and score nothing.
3. Recount of the four cells under the reading below.
4. Only then read results/t938 scripts, list every step the plan leaves open, rerun under the code's reading,
   and judge under it.

## My reading of the unstated steps (fixed now)

| Step | My reading |
|---|---|
| P locus | locus type starting with P (P0 P1 Pb Pc Pr Pt), any line marker @ + * = & |
| A and B pages | page header $L=A or $L=B in the same file; other pages out |
| Inline markup | `<%>`, `<$>`, `<!..>`, other `<..>` removed; `<->` and `<~>` become spaces |
| `[a:b]` (ZL) | first reading a |
| `{..}` and `'` | braces and apostrophes removed, content kept |
| `@NNN;` | one glyph |
| `?` | a glyph; words kept |
| EVA units | `c[tkpf]h`, `ch`, `sh`, `@NNN;`, else one character |
| Run units | EVA units, with a run of e or a run of i as one unit |
| Length | number of units |
| Folds | types shuffled with Random("944:<cell>"), dealt round-robin to 10 folds |
| Chain | start padded with two marks, end mark scored; interpolated trigram, bigram, unigram, uniform with Witten-Bell weights |
| Score | sum of log p over the glyphs and the end mark, divided by units + 1 |
| rho | Spearman (Pearson on mean ranks, ties averaged) |
| Pooling | weight = types in the length; lengths with all counts equal dropped |
| Bootstrap | types drawn with replacement within each length, score kept, re-ranked; se = SD over 200 draws |

## Decision rule

- A cell reproduces if |my rho - reported rho| <= .005 (reported values have 3 decimals; this is "to 2 decimals")
  and my call equals the reported call.
- supported: all four cells reproduce.
- refuted: a cell fails under the reviewed code's reading of the unstated steps, with a concrete case.
- undecided: a check cannot run.
- A difference that disappears when the code's reading of an unstated step is used is a plan defect, listed
  in the unstated-steps table, not a failing check.
- Exploratory (labeled): sensitivity to other fold seeds, backoff schemes and tie handling.
- Monte Carlo: fold assignment and the bootstrap are draws. The call margin (rho - 2se against .45) is large;
  I report how far rho moves across fold seeds.
