# T858: does an independent recount reproduce T842's once-only word count?

**Supported.** Reimplemented from the plan's rule, the recount gives T842's numbers exactly: B words,
once-only words, movable once-only words, the split subset, X, Xu and X1 in both readings. 31 checks pass,
0 fail. One further row (cell counts) is information only.

## Result

| Reading | Quantity | Recount | T842 |
|---|---|---:|---:|
| ZL | B words | 23,128 | 23,128 |
| ZL | once-only words | 2,913 | 2,913 |
| ZL | movable once-only words | 1,847 | 1,847 |
| ZL | once-only that split into two 5+ types / unsplit | 1,448 / 1,465 | 1,465 unsplit |
| ZL | X, Xu, X1 | 1,667, 551, 5 | 1,667, 551, 5 |
| IT2a | B words | 22,797 | 22,797 |
| IT2a | once-only words | 2,855 | 2,855 |
| IT2a | movable once-only words | 1,844 | 1,844 |
| IT2a | split / unsplit | 1,270 / 1,585 | 1,585 unsplit |
| IT2a | X, Xu, X1 | 1,594, 656, 5 | 1,594, 656, 5 |

X is counted directly: every pair of slotted once-only words on a B line, 2 or more places apart,
Levenshtein distance 2 or more, by a plain DP. Once-only pairs at one edit: 2,542 (ZL) and 2,455 (IT2a),
the same sets by wildcard hashing and by DP.

## The cells

No T842 output lists cell counts, so the partition is tested through the null mean. Under exchange within
cells the expected X has an exact form (per pair of cells: once-only counts, one-edit pairs, cell sizes).
From my cells:

| Reading | Exact E | T842 shuffle E (999) | Gate "nothing" arm E (200 copies) | Exact Eu | T842 Eu |
|---|---:|---:|---:|---:|---:|
| ZL | 1,622.71 | 1,621.10 (+2.1 SE) | 1,622.73 | 530.51 | 530.22 |
| IT2a | 1,578.05 | 1,577.08 (+1.2 SE) | 1,578.04 | 624.00 | 624.24 |

Against the 200-copy arm mean the match is to 0.02. A wrong or missing cell factor would move E by tens.
R from the exact E: +2.7% ZL, +1.0% IT2a (T842 +2.8%, +1.1%). Both are under the +3% floor, so the count
side gives T842's call. The placebo was not recomputed. My own 999-draw shuffle gives p .041 (ZL) and .24
(IT2a) against T842's .030 and .25, from a different seed.

Cells: 6,644 in ZL (2,188 hold a once-only word, 1,270 of those share the cell with another word) and
6,580 in IT2a (2,119 and 1,259).

## T842 code read

- Set iteration: `common` and `used` are sets used only for membership. The once-only list, near matrix and
  cells come from list order. No result depends on set order.
- Edit-distance filter: `near()` retyped (not imported) and compared with plain edit distance on every pair
  of once-only words within one unit of length (2.11 M ZL, 2.10 M IT2a pairs): 0 disagreements. It returns
  True for identical words, but the loop skips `j == k` and once-only words are distinct.
- Cell key `page*1000 + third*100 + first*40 + last*20 + slot`, times 10 plus length (2 to 8): the parts
  cannot collide.

## Limits

- **Not fully blind.** I read t842_clumps.py and the tokenizer in t806_tie.py (the plan says "T806's
  units") before writing mine. The unit pattern is the same, so its agreement is not an independent test.
  The line, slot, type and pair logic were written from plan.md.
- **A fill the plan leaves open.** `<~>` (6 times in ZL paragraph text) must count as a gap that separates
  words. If it joins them, ZL has 23,122 words, 2,916 once-only and X 1,668 (`recount_gapjoin.json`).
  Exploratory. T842's numbers need the gap reading, which T806's parser uses.
- **ZL's shuffle E is 2.1 SE under the exact value.** That is within chance for 999 draws, and the 200-copy
  mean agrees to 0.02.
- F252's 41% (B hapax) is not the same count as the 49.7% here. I compared only the number T842 stores,
  `once unsplit`.
- Ran under `python3 -B`, not `-I`: numpy is not found under `-I` on this machine.

## Files

| File | What it is |
|---|---|
| plan.md | rule, fills and check list, written before any count |
| checks.csv | 31 passing checks and the cell-count note |
| recount_base.json | counts, exact expectations, X cases per reading |
| recount_gapjoin.json | exploratory variant, `<~>` joins words |
| filter.json | near() against edit distance, all once-only pairs |

Scripts: `scripts/t858_recount.py`, `t858_filter.py`, `t858_compare.py`, run in that order.
