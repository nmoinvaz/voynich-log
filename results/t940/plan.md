# T940 plan: does a slot-class null account for B's low repeat share? (#543)

Seed `Random(f'940:{label}')`. Script `scripts/t940_slot.py`. Frozen before any manuscript D is computed. Follows T936 (#539) in every respect except the null.

## Hypothesis
After each glyph's slot class is held fixed, B's types still repeat a glyph (not in a row) less often than natural types. Two-sided call; supported means slot grammar does not account for T936's result.

## Data
Same as T936: ZL3b-n and IT2a-n running text, A and B by page language (T865 parse, all words, labels excluded). Cell sizes: IT2a-A 11,081, IT2a-B 22,797, ZL3b-A 11,194, ZL3b-B 23,002 words. Glyphs as in T859.

## Statistic
Types (distinct spellings in the cell) of 4 or more glyphs. R = share of those types in which some glyph occurs twice with at least one glyph between the two.

Slot class: for each glyph, its mean relative position ((index + .5) / length) over the cell's scored types, each type counted once per glyph occurrence. Glyphs are sorted by that mean (ties by first appearance in sorted-type order) and cut into 5 classes of equal glyph-occurrence counts. The same procedure is applied to every text from that text alone. Each type keeps its class sequence.

Null: glyphs are shuffled among positions of the same class across all scored types. Null mean = mean R over 20 shuffles. D_slot = R - null mean. p_low and p_high from 1,000 shuffles (D* = R* - the same null mean): p = (1 + shuffles at least as extreme) / 1,001. D weighted by token counts is reported only.

## Natural reference
Bible stretches at the cell's own size, 19 languages x positions .05, .45, .85 (57 per cell); positions .25 and .65 (38) are held out. Pilot (Bible only, no manuscript number), D_slot at the four cell sizes:

| cell size | min | q05 | median | q95 | max |
|---|---|---|---|---|---|
| IT2a-A 11,081 | -.080 | -.054 | -.009 | +.040 | +.058 |
| IT2a-B 22,797 | -.061 | -.055 | -.006 | +.027 | +.048 |
| ZL3b-A 11,194 | -.079 | -.051 | -.006 | +.037 | +.059 |
| ZL3b-B 23,002 | -.064 | -.056 | -.006 | +.026 | +.048 |

## Call per cell
* "below natural": D_slot < smallest of the 57 and p_low <= .0025.
* "above natural": D_slot > largest of the 57 and p_high <= .0025.
* "natural-like": D_slot between the 5th and 95th percentile of the 57.
* "undecided" otherwise.

## Verdict
* SUPPORTED (slot classes do not account for it) if B is "below natural" in both readings.
* REFUTED (slot classes account for it) if B is "natural-like" or "above natural" in both readings.
* CONTROL-FAILED if any B gate or control fails.
* Otherwise UNDECIDED.
A is reported only; A's gates and controls are information. No bar changes after this plan is frozen.

## Gates (1,000 copies per cell; copies are slot-class shuffles of the cell's lexicon, never its spellings)
Plants start from a slot-class shuffled copy. Below plant: with chance s a type holding a repeat has its second copy replaced by a glyph the type lacks (drawn by glyph frequency). Above plant: with chance s a type with no repeat gets one glyph overwritten by a copy of an earlier glyph at least two places back. s is bisected on 8 copies (14 steps) for the target. Targets are the Bible-only reference minimum - .06 and maximum + .06, rounded: B below -.12, above +.11; A below -.14, above +.12.
| gate | copy | bar |
|---|---|---|
| 1 | shuffled copy called "below natural" or "above natural" | <= 10 |
| 2 | below plant called "below natural" | >= 900 |
| 3 | the same plant called "natural-like" | <= 100 |
| 4 | above plant called "above natural" | >= 900 |
| 5 | the same plant called "natural-like" | <= 100 |
Reachability: the below plant needs the slot-null mean on the cell's lexicon to be at least the target's size; if bisection cannot reach the target, gate 2 fails and the arm is control-failed. Dry run (plants only, 200 copies, B cells): all calls 200 of 200, calibrated D -.119 to -.122 and +.111 to +.112, shuffled D mean +.001 to +.003, sd .006.

## Controls (Bible only)
| control | bar |
|---|---|
| 57 reference stretches, leave one language out, called outside natural (either side) | <= 9 |
| 57 reference stretches called "natural-like" | >= 44 |
| 38 held-out stretches called outside natural against the 57 | <= 6 |
| 38 held-out stretches called "natural-like" | >= 29 |
Bars are T936's. Pilot (all four cells): outside 4 of 57 each; natural-like 48, 50, 48, 50 of 57; held-out outside 0, 2, 0, 3, natural-like 33, 32, 33, 32 of 38.

## Determinism
`python -I` rerun of the gate and control files, byte-identical, at most 2 processes at once.

## Beside (no verdict)
At ZL3b-B's size, for Timm (20), Naibbe, Dante verse and the manuscript cell: D_slot, token-weighted D_slot, call against ZL3b-B's slot natural range, T936's plain-null D, and D under T395's three-class null (core / mantle / crust layers, each type keeping its layer sequence; same 20 and 1,000 shuffles). Timm conforms to the layers at 96%, so it is the in-family comparison. Not run: hands, other bin counts, other length cutoffs.

## Caveats
Slot classes come from each text's own positions, so a text with sharper glyph positions gets a stronger null; the natural range is built the same way. Five bins by mean position are a data-derived order, not Stolfi's layers (reported beside). The author had seen T936's B result (R .39 to .40, D -.13) before this plan; the rule, bins and bars were set from Bible-only and plants-only runs.
