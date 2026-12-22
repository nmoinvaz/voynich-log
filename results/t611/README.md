# T611 · Words beginning with y favor later line openings

In both Currier sections, a y-word on the first line of a paragraph rarely occupies the first
slot. On later lines it opens the line far more often than a within-line shuffle predicts.
The percentages below ask where y-words occur. The denominator is all y-words in that row.

| Section | Paragraph line | Opens / y-words | Observed | Shuffled |
|---|---|---:|---:|---:|
| A | First | 3 / 89 | 3.37% | 11.20% |
| A | Later | 228 / 615 | 37.07% | 15.11% |
| B | First | 6 / 128 | 4.69% | 9.82% |
| B | Later | 349 / 844 | 41.35% | 11.75% |

**Mixed** under the [fixed rule](plan.md). The top ten types account for 33.51% of the excess in A
and 37.23% in B. Neither a small set of formulas nor a broadly spread spelling habit meets its
threshold. Ranking on observed openings can exaggerate concentration. The single glyph y itself
has almost no excess in A and leads the list in B.

Removing y leaves an interior word at similar rates in B. The difference is larger in A.
These length-matched comparisons are descriptive. They use T379's gap-aware sample, which
excludes paragraph starts and one-glyph words. The main tables use T583. The hand code @ is
reported as supplied in the header, without attributing the page to a particular person.

## Checks

F679's counts and fractions agree exactly. Removing one opening triggered the check.
The synthetic type distributions gave the intended readings. A second run reproduced every row.

| Shuffled check | Within two SDs / 200 | Share |
|---|---:|---:|
| A | 192 | 96.0% |
| B | 187 | 93.5% |
| Pooled | 194 | 97.0% |

The preregistered pooled check passed. Section B alone fell below 95%. A separate requirement
for each section would have stopped the analysis. The SDs describe variation under within-line
shuffling. Neither the SDs nor the descriptive z values account for selection among rows.

[All tables, including comparisons with seven other glyphs](t611.md)

## Reproduce

From the voynich-log worktree with standard checkout locations, run

```sh
nice -n 10 python3 -I -B scripts/t611_openings.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t611/t611.md -
```

Append `--mutate=drop` to the Python command alone to reproduce the failed count check.
