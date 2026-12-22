# T953 plan: do Voynich lines fill a width as tightly as medieval scribes' lines do? (#556)

Seed `Random(f'953:{label}')`. Script `scripts/t953_fill.py`, reusing T942's medieval reader (`scripts/t942_medieval.py`) and T652's sources. Frozen before any manuscript R is computed.

## Hypothesis
Beyond their word counts, Voynich lines hold a glyph width (fill a margin) more or less tightly than real medieval scribes' lines do. Two-sided; supported means R is outside what any of 17 medieval witnesses shows.

## Data
ZL3b-n and IT2a-n running text, A and B by page language, P lines (T942 parse: a-z words, bracket alternatives read as the first choice, labels excluded). A paragraph starts at @ or * or at the first P line of a page. Cells: IT2a-A, IT2a-B, ZL3b-A, ZL3b-B (B decides).

Unit = a paragraph of 4 or more lines. Interior lines = every line but the first and the last of the unit, kept when clean (every token between spaces is a plain a-z word, so no word was dropped from the line's width). A unit with fewer than 2 clean interior lines is skipped. Line total = glyph count of its words (letters) plus one space between words. Interior lines (units): IT2a-A 1,237 (138), IT2a-B 2,227 (104), ZL3b-A 1,175 (138), ZL3b-B 2,131 (104).

Medieval witnesses (T652 sources, 202 file hashes equal `results/t652/SHA256SUMS`, copy in `medieval_hashes.txt`): a block is the unit; the first and last lines of a block are not interior; a line is also set aside when T942's reader flags it (continues the line above, or its last word was cut). 17 witnesses have 600 or more interior lines: D1 to D4, H1, H11 to H13, H2 to H5, H7, H9, P1, V06, VA (`natural.csv`).

## Statistic
Per unit u with n_u interior lines: CV_u = sd/mean of its line totals (population sd). S = sum over units of n_u CV_u divided by the total number of interior lines. Null: words shuffled within each unit among its interior lines with every line's word count kept, 1,000 shuffles; null mean M. R = S / M. R < 1 means lines fit a width beyond their word counts. p_low = (1 + shuffles at most S) / 1,001; p_high the mirror.

## Natural range
Min to max of R over the 17 witnesses, computed from medieval text only before any Voynich R (`natural.csv`): min .3478 (D3), max 1.0300 (P1, a verse witness, p_high .001). Call per cell and reading:
* below natural: R < min and p_low <= .0025.
* above natural: R > max and p_high <= .0025.
* natural-like: min <= R <= max.
* undecided otherwise.
Because the range reaches 1.03, "natural-like" does not by itself say a text fits a width; p_low against the shuffle null is reported beside every R as information.

## Verdict (B decides; A information only)
* CONTROL-FAILED if any B gate, the leave-one-witness-out control or the determinism check fails.
* SUPPORTED if R is below natural in both B readings, or above natural in both.
* REFUTED if both B calls are natural-like.
* Otherwise UNDECIDED.
A's gates are information. A failed gate ends the arm as control-failed; the manuscript R may then be scored descriptively, outside the verdict. No bar changes after this plan is frozen.

## Gates (1,000 copies per cell; each copy is a within-unit shuffle of the cell's own words with every line's word count kept, never its line order)
The null of a copy does not depend on the copy (within-unit word multiset and line word counts are the same), so one null of 1,000 shuffles per cell serves all its copies.
Plants start from a shuffled copy and make q x (words) proposals: pick two words of one unit on different lines; swap them when that lowers (tighten) or raises (loosen) the sum of squared line totals. q is bisected on 8 copies (14 steps) to the target.
| gate | copy | bar |
|---|---|---|
| 1 | shuffled copy called "below natural" or "above natural" | <= 10 of 1,000 |
| 2 | tighten plant (R .32) called "below natural" | >= 900 |
| 3 | the same plant called "natural-like" | <= 100 |
| 4 | loosen plant (R 1.05) called "above natural" | >= 900 |
| 5 | the same plant called "natural-like" | <= 100 |
| 6 | medieval leave-one-witness-out (each witness against the min to max of the other 16, with its own p) called outside natural | <= 2 of 17 |
Gate 6 is a Bible-free control on the natural arm. The two witnesses that set the min and max sit outside by construction when their p allows, so the bar has no slack for a third.
Plants-only dry run on both B cells (200 copies): the tighten move cannot reach the filed R .25. Its floor at 1,000 proposals per word is R .284 (ZL3b-B) and about .31 (IT2a-B); the swap rule is the filed one. The tighten target is therefore .32, below the natural min by .03 and above both floors, set from this plants-only run before any manuscript R. Loosen R 1.05 reaches its target; ZL3b-B calls 196 of 200 above natural. Shuffled copies outside natural 0 of 200. Null relative sd of R is .007 (B).

## Determinism
`python -I` rerun of the gate files, byte-identical, at most 2 processes at once.

## Beside (no verdict)
1. R with word length counted in EVA units (ch, sh, ckh, cth, cph, cfh as one glyph), all four cells, compared with the same natural range.
2. R with lines that carry a drawing-gap mark excluded, all four cells.
3. A cells appear in every table as information.
Not run: other paragraph-length cutoffs, other unit definitions, letter-width weights.

## Caveats
Medieval abbreviation, justification fill and verse (P1) set the natural range; a Voynich scribe may follow neither. Glyph widths differ (ch, sh are wide); the beside units reading checks one version. Line counts of interior lines carry the narrowing beside drawings because word counts are kept. The author had seen no Voynich line-total statistic before this plan; the medieval R values and plant floors were the only numbers seen.
