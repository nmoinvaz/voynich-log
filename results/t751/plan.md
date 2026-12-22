# T751 · Plan

Issue #354. Branch runs/i354-t751. Written and committed before any IT2a join rate or correlation was computed.

## Question

ZL and GC2a doubt the same glyph pairs (T745). IT2a marks no doubt and often joins words at doubly marked gaps (T744). Do IT2a's joins at ZL gaps follow the same glyph pairs the doubtful marks follow?

## Data

Manuscript statistics only, the T744 matching.

* Lines readable in ZL3b-n and IT2a-n with the same unspaced atomic glyph string, fully readable, no drawing gap (`t744_shared.parse`).
* Unit: each ZL gap on a matched line, as T745's eligible gap (`t745_gaps.slots`, checked equal on every line).
* Doubtful: the ZL gap carries a comma.
* IT joins: IT2a has no word division at that glyph offset.
* Class pair: T745's left glyph class of the left word's last glyph and right glyph class of the right word's first glyph, 64 pairs.

## Statistic

Spearman correlation, over class pairs with at least 30 ZL gaps on the matched lines, between IT2a's join rate and ZL's doubtful rate on the same gaps (ranks averaged for ties, T745's `spearman`).

Null: IT2a's join flags are exchanged uniformly among each line's ZL gaps (T745's `exchange`, line totals kept), 10,000 draws, `Random(751)`. P is the inclusive upper tail, (1 + draws at or above) / (1 + draws).

## Gate (first)

Plant a 2:1 pair pattern as T745 did. On the real class sequence of the matched gaps, ZL doubtful flags and IT2a join flags are drawn independently with probability scale × WEIGHT[pair], WEIGHT = 2 on even sums of the left and right class indices and 1 on odd sums. Scale is set so each total equals the observed total (doubtful marks, joins). The observed per-pair rates are not used.

20 copies. Copy c plants with `Random(1751000 + c)`. The null is recomputed on every copy with `Random(751)`. A copy is detected at p < .05. Untestable if fewer than 16 of 20 are detected.

The gate prints only the line, gap and total inventories, the planted totals and the trial statistics. It prints no observed per-pair or overall IT2a join rate and no observed correlation. The gate output is committed before the score runs.

## Decision

| Gate | p | Call |
|---|---|---|
| under 16 of 20 | any | untestable |
| 16 or more | below .05 | same pairs |
| 16 or more | .05 or above | not |

Applies to the All sample. A and B are descriptive.

## Beside

* The same IT2a join rates against GC2a's doubtful rate (T745 rates over all of its gaps) and against ZL's T745 rate over all of its gaps, on pairs with at least 30 gaps in both readings. Same exchange draws.
* ZL against GC2a on the kept pairs, no test.
* IT2a's splits inside ZL words: for every glyph boundary inside a ZL word on a matched line, whether IT2a cuts there, by the same pair classes. Spearman against ZL's doubtful rate over pairs with at least 30 ZL gaps and 30 inner positions, under an exchange of the cut flags within the line among that line's inner positions (`Random(751)`).
* A and B samples (by the line's section letter).

## Files

* `scripts/t751_join.py` (phases fixture, gate CHUNK, score SAMPLE), `scripts/t751_run.sh`.
* Fixture checks the classes, joins and inner cuts on a toy line, the decision thresholds, the checkerboard, the correlation and tail. Five mutations (`join`, `edge`, `rank`, `line`, `tail`) each fail it.
