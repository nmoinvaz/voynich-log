# T761 plan: does the line-end tie fall as the two ends move apart? (exploratory)

Issue #364. Written and committed with the script and fixture before any binned total. The gate prints exact expectations and bin sizes (inventory) and exchanged-and-planted results only. T759's equal-length split (word counts, O/E 1.17) is already seen, so this is exploratory.

## Units and statistic

T759's units (imported check: page, last words and word counts equal `t759_ends.units`): consecutive continuing paragraph lines, the pair being each line's last readable word, upper then lower, T658's 12 first-glyph classes, the seven-pair total (y>o, y>d, o>q, d>q, s>q, q>ch, q>sh). ZL3b-n primary, IT2a-n beside.

Distance: the absolute difference in glyph count between the line and the line above, counting every kept word's glyphs (T658's glyph tokens: ch, sh, ckh and so on count once). Bins, fixed here: 0 to 2, 3 to 5, 6 to 9, 10 to 14, 15 or more.

## Exchange and per-bin numbers

The lower words are exchanged among the units of the same page and the same bin, so each bin's expectation is exact (`t705_break.expected` per stratum, strata are bin and page) and a bin's composition cannot produce a trend by itself. 10,000 draws, `Random(761)`. Every bin's null mean must match its exact E within four standard errors. Per bin: O, E, O/E, a 2,000-draw whole-page bootstrap interval (`default_rng(761)`, percentiles 2.5 and 97.5, over the pages that have units in the bin), and the upper-tail p of its total.

## Trend statistic

Spearman between bin rank (1 to 5) and per-bin O/E (bins with E > 0 only, average ranks for ties). Its null: the same 10,000 draws, each giving per-bin totals and a Spearman. The test is one-sided for a falling tie: p = (1 + draws with rho at or below the observed) / 10,001. The upper-tail p is also reported.

## Gate (first)

Plant a tie of 1.37 in the nearest bin only, 20 copies per reading: for each fresh exchanged copy, the bin's planted total is Binomial(n, 1.37 E / n) (T739's design, as in T759) pushed by T708's plant inside that bin's strata only. Detected when the trend test gives p < .05 on the copy. A reading detected in fewer than 16 of 20 is not testable. False positives on the 20 unplanted copies are reported.

Expected before running: a plant in one bin of five leaves the other four ranks free, so a rho low enough to reach p < .05 (near -0.9 with five bins) is not likely. The gate may fail. The rule below is applied as written.

## Decision

Applied to the primary variant, both readings.

| Call | Rule |
|---|---|
| nearby-glance | rho negative at p < .05 in both readings |
| no trend | the gate passed in both readings and p >= .05 in both |
| mixed | anything else (including a failed gate) |

## Beside

* The same bins by word-count difference. Bins fixed here: 0, 1, 2, 3, 4 or more words.
* The same glyph-count bins with the last glyph of each last word as the class. Only y>o and y>d have expectation, so bins with E = 0 drop out of the Spearman.
* After the gate result is committed, post hoc: a gate with a graded plant (1.37, 1.28, 1.19, 1.10 in bins 1 to 4, none in bin 5), to say whether the trend test could detect a steady fall at all.

## Fixture

T759's fixture (which runs T721's and T708's), a toy set checks units against T759's, glyph counts, bin edges at every boundary, bin sums against the stratum totals, the exchange, Spearman (including ties), the trend over bins with no expectation, the tail p, eight verdict cases and the 16-of-20 threshold. `--mutate=edge` (first bin to 0 to 3), `sign` (any sign of trend counts), `cut` (15 of 20) and `ungated` (no trend without a passing gate) each fail it.

## Run

`scripts/t761_run.sh gate ZL3b` and `gate IT2a` in parallel, commit, then `score ZL3b` and `score IT2a`, then `report`. Two processes at nice 10.
