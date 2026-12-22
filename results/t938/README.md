# T938 (#541): does a Voynich word's frequency follow its spelling?

**supported.** In all four variants the rank correlation between a word type's count and how probable its spelling is, at equal length, is .63 to .64. No natural text, coded text or generator among the controls reaches it.

Plan and rule: [plan.md](plan.md).

## Gate

| Row | Texts | rho | Needs | Result | Gate |
|---|---|---|---|---|---|
| Bibles and medieval manuscripts | 52 | .07 to .34 | low >= 95% | 52 low | pass |
| The same, 5% noise | 52 | .17 to .42 | low >= 95% | 52 low | pass |
| Word-for-word codes of Bibles | 57 | .09 to .26 | low >= 95% | 57 low | pass |
| Timm's texts | 20 | .50 to .56 | high >= 95% | 20 high | pass |

## Manuscript ([results.csv](results.csv))

High needs rho - 2se > .45.

| Reading | Units | Words | Types | rho | se | Call |
|---|---|---|---|---|---|---|
| ZL3b | eva | 34,233 | 6,868 | .635 | .008 | high |
| ZL3b | runs | 34,233 | 6,868 | .631 | .007 | high |
| IT2a | eva | 33,878 | 6,947 | .638 | .007 | high |
| IT2a | runs | 33,878 | 6,947 | .634 | .007 | high |

## Beside the verdict ([beside.csv](beside.csv))

| Text | Texts | rho | High | Low | Neither |
|---|---|---|---|---|---|
| Glyph chain on Latin, order 1 | 20 | .28 to .38 | 0 | 20 | 0 |
| Glyph chain on Latin, order 2 | 20 | .37 to .44 | 0 | 19 | 1 |
| Glyph chain on Latin, order 3 | 20 | .23 to .26 | 0 | 20 | 0 |
| Trigram chain on Voynich words | 80 | .59 to .62 | 80 | 0 | 0 |
| Medieval, 15% noise | 14 | .23 to .45 | 0 | 10 | 4 |
| Medieval under 10,000 words | 10 | .08 to .22 | 0 | 9 | 1 |
| Naibbe | 1 | .41 | 0 | 1 | 0 |
| Naibbe, 5% and 15% noise | 2 | .54 and .58 | 2 | 0 | 0 |

The manuscript is above all 20 Voynich-trained chain texts of each variant.

## Checks outside the rule (exploratory)

| ZL3b, eva units | Types | rho |
|---|---|---|
| As filed | 6,868 | .64 |
| Words with rare glyphs dropped | 6,416 | .64 |
| Doubtful spaces (commas) joined | 7,796 | .60 |

IT2a has no doubtful spaces; dropping its rare glyphs gives .64. Before filing, an extra sign added at the start or end of 5% to 30% of words left the Bibles at .12 to .25, so line-edge glyph variants are unlikely to explain the score.

## Limits

- Supported speaks against word-for-word writing of a language, coded or not. It does not separate a copying generator from a word-splitting cipher with copying errors: Naibbe with 5% noise reads high.
- The medieval set is the 14 manuscripts with 10,000 or more words. The other 10 are beside; counting them in the natural row gives 61 of 62 low, still a pass. Their 5% noise copies were not scored.
- A word broken across two manuscript lines stays in two pieces.
- Lengths are weighted by their number of types; the pilot used that number minus one.

## Run

```
t938_run.py DL REPO MED results/t938 gate
t938_run.py DL REPO MED results/t938 score
t938_run.py DL REPO MED results/t938 beside
```

MED holds the T652 source folders. Their hashes are in [medieval.sha256](medieval.sha256) and match `results/t652/SHA256SUMS`. `uv run --no-project --with numpy`, one process at nice -n 10, one BLAS thread. All CSVs and the verdict are byte-identical on a rerun with `python -I -B`.
