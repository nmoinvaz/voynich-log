# T414 rule, fixed before any run

Issue #36. Log base a0a4184, archive 816e49d8. Old result files are kept; new ones go only in `results/t414/`.

## Variants

- **ZL**: as before (`,` uncertain space = word break).
- **ZL-join**: `,` removed and the two sides joined into one word. Robustness row only; not part of the verdict.
- **IT2a**: `IT2a-n.txt` through the same loader. IT2a has no `,`, so it has one variant.

Every other loader step stays as it was (unreadable words dropped, `<->` read as a space in the S and P formats).

## Verdict per item and fix

- **stands**: the item's original rule passes under the fix in ZL and in IT2a;
- **weakened**: it passes in one of the two;
- **fails**: it passes in neither;
- **not applicable**: the original rule cannot be applied as written (reason given).

## Original rules applied (parts 1 and 2)

| Item | Test | Rule |
|---|---|---|
| 1 | T219 | both-off ratio >= first-off ratio + .3 in A and B, with poured Latin's both-off <= 1.1 |
| 1 | T225 | controls pick their cells (model 4 a1 b0, poured Latin a0 b0); the Voynich best cell has a >= 1 and b >= 1 in A and B (F223's reading). Item 1 passes if T219 and T225 both pass |
| 3 | T335 direction z | no rule of its own for the Voynich (T388 1.1): not applicable. Numbers reported |
| 5 | T326 | controls pass (planted key z >= 3 in A and B; at most 1 of the 6 Latin/redrawn negatives at z >= 3); the item (no message) passes if the Voynich combined z < 3 |
| 7 | T367 | per layout, word-like if each of R end-start, R end-end, R start-start lies inside the natural range (Latin, Italian, German poured, 3 offsets) widened 1.5x; item passes if A and B are word-like |

Natural references and controls are rebuilt in each variant's own layout.

## Part 2: within-page null

Partners are shuffled only among pairs of the same page, in new functions beside `mx.pair_excess` and `t362.excess_mi` (old defaults unchanged). T219, T225 and T367 are rerun with it on ZL and IT2a under the rules above; old (whole-text) and new values side by side.

## Part 3: quire intervals

- Unit: the quire (`$Q`). Within A or B, the quires holding pages of that language are drawn with replacement, all their pages kept. A+B statistics draw from all quires.
- 1,000 draws for glyph-level statistics, 200 for word-level ones (items 1 and 7), seed 414. Permutation nulls inside a draw use 20 shuffles (only the null mean is needed for an excess).
- Leave-one-quire-out: the statistic with each quire dropped in turn; min and max reported, and any quire whose removal flips the rule is named.
- Interval: basic bootstrap 95% (2x estimate minus the 97.5th and 2.5th percentiles), because duplicated quires inflate plug-in MI. The percentile interval is shown beside it.
- A presence rule passes under intervals if its bar lies below the interval's lower end: 0 bits for an excess, O/E 1, or the item's own bar where it has one (T219: difference .3; item 6: peak .05; item 8: excess .02). T225 passes if the best cell has a >= 1 and b >= 1 in at least 95% of draws. Item 7 passes if each ratio's interval lies inside the widened natural range (natural range from point estimates).
- Absence claims (item 4's stop, item 5) have no stated margin: not applicable; intervals reported.

| Item | Main statistic |
|---|---|
| 1 | T225 core excess (bits) per cell and the pick; T219 both-off minus first-off |
| 2 | in-line junction excess (bits; null: right word within its line and place class, as T327) and same-glyph O/E |
| 3 | conditional MI excess (bits), end -> F given rest, end -> rest given F (descriptive) |
| 4 | junction excess across line breaks vs in-line at equal n (descriptive); same opening glyph as the line above, O/E |
| 5 | T326 MI excess (bits), opening -> words 3-5 (descriptive) |
| 6 | T358 peak and O/E at d = 0, A+B |
| 7 | T367 ratios R end-start, R end-end, R start-start |
| 8 | T375 centered excess of `m` at line end, A+B |
| 9, 10 | if time: next-word `q` after `sh` vs `ch` (points); T402 end lock |

## Part 4: multiplicity

Benjamini–Hochberg at q = .05 within each family, one-sided normal p from the logged z where no permutation p exists:

- item 6: every Voynich look at the line-to-line first-glyph question (T343, T348, T355, T356, T357, T358, T371);
- item 8, stem part: every glyph's stem-side excess test in T375 (ZL), and separately in IT2a where logged.

A claim that fails BH is reported as exploratory.

Anything chosen after seeing results is labeled exploratory.
