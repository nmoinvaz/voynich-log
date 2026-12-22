# T938 (#541): does a Voynich word's frequency follow its spelling?

## Hypothesis

A Voynich word type's frequency follows how probable its spelling is under a glyph chain more than in any natural text, as in text strung glyph by glyph or copied and modified.

## Rule (as filed)

Seed `Random(f'938:{label}')`. P loci of A and B pages, gaps and commas as spaces. Each word type is scored by mean log probability per glyph (end included) under a glyph trigram chain with backoff trained on the other types only (10 folds, each type scored once). rho is the rank correlation of count with score within each length with 20 or more types, pooled by type count. se is from 200 bootstraps of types. Variants: ZL3b and IT2a, EVA and run units.

Per variant: **high** if rho - 2se > .45; **low** if rho + 2se < .45; else **neither**.

Verdict: **control-failed** if a gate fails; **supported** if all four are high; **refuted** if all four are low; else **undecided**.

## Gate (committed before the manuscript's rho)

Control stretches at ZL3b's token count, shorter texts whole.

| Row | Texts | Needs |
|---|---|---|
| natural | Bible stretches and medieval manuscripts in their own spelling | low >= 95% |
| noise5 | the same with one random letter changed, added or dropped in 5% of words | low >= 95% |
| codes | word-for-word codes of Bibles: fixed letter code, flat homophones, 6:3:1 homophones | low >= 95% |
| timm | Timm's 20 texts | high >= 95% |

## Beside, no verdict

Glyph chains of order 1, 2 and 3 on Latin; a trigram chain trained on Voynich words; medieval text with 15% noise; Naibbe clean and with 5% and 15% noise. 20 chain texts per group.

## Choices the filing left open, fixed here before any run

- **Medieval set:** the manuscripts with 10,000 or more words, 14 of the 24 that T652's loaders read. This is the pilot's set and gives the filed pilot counts (14, and 52 with noise). The other 10 are scored beside, whole (`medieval-short`).
- **Words:** T652's loaders as the pilot used them. A word broken across two lines stays in two pieces.
- **Pooling:** each length is weighted by its number of types. The pilot weighted by that number minus one. A length where every type has the same count is left out.
- **Bootstrap:** types are drawn with replacement within each length and ranked again.
- **Files:** the medieval sources are checked against `results/t652/SHA256SUMS`; the hashes are written to `medieval.sha256`.

## Read before scoring

Supported speaks against word-for-word writing of a language, coded or not, but does not separate a copying generator from a word-splitting cipher with copying errors (Naibbe with 5% noise read high in the pilot). Refuted does not show language (Naibbe and glyph chains read low).
