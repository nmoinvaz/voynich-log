# T721 plan: do restarts after a plant stem carry the opening pairs?

Written and committed with the power gate (`gate_ZL3b.json`, `gate_IT2a.json`), before any observed seven-pair count, O/E or interval. Computed so far: the fixture, the pair inventory, the exact expectation of the seven-pair total under the same-page exchange, and the plant trials on exchanged data.

## Question

T658's seven opening pairs tie a line's first word to the first word above. T708 found they do not tie words straight above each other mid-line. After a plant stem the next word opens like a line start (T434c). If the pairs belong to starting any run of writing, a post-stem word pairs with the post-stem word above. If they belong to the left margin, it does not.

## Units

- Post-stem pairs: T343's, taken from `t343_stem_columns.pairs` unchanged. Consecutive lines of one paragraph on one page, both split by a ZL <-> gap. The upper word is the first word after the first split of line n, the lower word the first word after the first split of line n+1. T343 had 452 pairs on ZL; the count here is reported (452 on ZL3b, 465 on IT2a).
- Classes: first glyph in T658's 12 classes (`t658_screen.classify`).
- Reference, same pages: T343's line-opener pairs (first word of line n+1 under the first word of line n, same line rule) on the pages that have post-stem pairs. Same code, same statistic.
- Beside: the last word before the first split on line n+1 under the first word after the split on line n (no prediction); same-glyph pairs (O, E and O/E per class, post-stem and openers).

## Statistic

T708's seven-pair total (y>o, y>d, o>q, d>q, s>q, q>ch, q>sh), counted with `t705_break.total`. Expectation: the lower words exchanged within the page (stratum = page), exact `t705_break.expected`; 10,000 exchanges, `Random(721)`, upper tail p = (1 + number of draws at or above the observed total) / 10,001 (`t668_hands.tail`). The simulated mean must match the exact total within four standard errors. O/E interval: 2,000 whole-page bootstrap draws, `default_rng(721)`, percentiles 2.5 and 97.5, ratio of summed observed to summed expected.

## Power gate (run first)

Plant the seven pairs at ratio 1.37 among the post-stem pairs as T708 did: 20 fresh exchanges of the real pairs (lower words swapped within pages), each pushed by T708's plant to a total of round(1.37 x exact E). A trial is detected when its total has p < .05 against the same exchange null. Untestable if fewer than 16 of 20 are detected. Unplanted exchanges give the false positives. Gate run on ZL3b and IT2a; no observed count is computed in the gate.

## Verdict (ZL3b, primary)

| Verdict | Rule |
|---|---|
| untestable | gate detected in fewer than 16 of 20 |
| run-start habit | post-stem total above expectation at p < .05 |
| margin habit | p >= .05 and the post-stem O/E interval's upper end lies below the same-page openers' O/E (the point ratio) |
| mixed | anything else |

IT2a is scored the same way beside and does not change the ZL3b verdict.

## Fixture

T708's fixture (through T658's and T702's); a toy set of lines with gaps checks the post-stem pairs, the last-word-before-split pairs and the opener pairs against hand-written lists (page change, paragraph start and end excluded); a bootstrap with identical pages collapses to 1; page totals equal stratum totals; eight verdict cases; the 16-of-20 threshold; the plant reaches its target and keeps the inventories. `--mutate=lastgap` (last split instead of first), `strict` (interval boundary inclusive) and `cut` (15 of 20) each fail it.

## Run

`scripts/t721_run.sh gate`, commit, then `score`, then `report`. One process at nice 10.
