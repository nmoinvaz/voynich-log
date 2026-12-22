# T942 plan: do one-off words gather at line ends or starts beyond their length? (#545)

Seed `Random(f'942:{label}')`. Scripts `scripts/t942_hapax.py` (main), `scripts/t942_medieval.py` (beside). Frozen before any manuscript E is computed.

## Hypothesis
A line's first or last word is a one-off (a type seen once in the cell) more or less often than its length predicts. Two-sided call; supported means a line edge carries an effect that word length does not explain.

## Data
ZL3b-n and IT2a-n running text, A and B by page language, P lines (T865 parse, all words, labels excluded; checked equal to the T865 loader in `reader.csv`). Cells: IT2a-A 11,081 words, IT2a-B 22,797, ZL3b-A 11,194, ZL3b-B 23,002. Eligible lines hold 3 or more words (A about 1,515 lines, B about 2,438).

## Statistic
Per cell, h = the word is a type with count 1 in the cell. e(l) = share of h over all the cell's tokens of length l letters. E_first = mean over eligible lines of h(first word) - e(length of first word); E_last likewise for the last word. No third statistic. e stays fixed under any rearrangement of the tokens.

Null: word tokens shuffled within each page (h and length move together), every line's length kept, 1,000 shuffles. p_low = (1 + shuffles at most E) / 1,001; p_high likewise. The null mean is about 0 and E is used uncentered, as in the Bible reference.

## Natural reference
Bible stretches of the cell's own size (B.stretches: 19 languages x positions .05, .25, .45, .65, .85). Each is wrapped to the cell's own line lengths (lengths drawn at random from all the cell's lines, a final short line dropped) and cut into pages by cycling the cell's page line counts, seeded by `wrap:{cell}:{lang}:{i}`. Reference = the 57 at positions .05, .45, .85; held out = the 38 at .25, .65. Pilot (Bible only, no manuscript number), E at the four cell sizes (`natref.csv`):

| cell | stat | min | q05 | median | q95 | max |
|---|---|---|---|---|---|---|
| IT2a-A | first | -.0139 | -.0104 | .0020 | .0098 | .0121 |
| IT2a-A | last | -.0109 | -.0077 | -.0003 | .0111 | .0162 |
| IT2a-B | first | -.0114 | -.0090 | .0000 | .0096 | .0110 |
| IT2a-B | last | -.0110 | -.0072 | -.0011 | .0048 | .0076 |
| ZL3b-A | first | -.0097 | -.0080 | -.0014 | .0099 | .0163 |
| ZL3b-A | last | -.0152 | -.0096 | -.0001 | .0120 | .0150 |
| ZL3b-B | first | -.0088 | -.0065 | -.0003 | .0074 | .0151 |
| ZL3b-B | last | -.0084 | -.0058 | .0013 | .0103 | .0144 |

Caveat: wrapped Bible has no real line layout, so this is the no-line-effect range, not scribes' lines. The medieval arm below supplies real lines.

## Call per statistic and cell
* "below natural": E < smallest of the 57 and p_low <= .0025.
* "above natural": E > largest of the 57 and p_high <= .0025.
* "natural-like": E between the 5th and 95th percentile of the 57.
* "undecided" otherwise.

## Verdict (B decides; A information only)
* CONTROL-FAILED if any B gate, B control or determinism check fails.
* SUPPORTED if E_first or E_last is "below natural" in both B readings, or "above natural" in both.
* REFUTED if all four B calls (two statistics, two readings) are "natural-like".
* Otherwise UNDECIDED.
A's gates and controls are information. A failed gate ends the arm as control-failed; the manuscript E may then be scored descriptively, outside the verdict. No bar changes after this plan is frozen.

## Gates (1,000 copies per cell and statistic; copies are within-page shuffles of the cell's own tokens, never its line order)
Plants start from a shuffled copy. Above plant: each eligible line's first (or last) word, with chance s, swaps its one-off flag with a same-length one-off word on the same page that is neither a first nor a last word of an eligible line (so the word becomes a one-off). Below plant: the same swap with a repeated word (the word becomes a repeat). Swaps need a partner of the same page and length; a line without one is left alone. s is bisected on 8 copies (14 steps) for the target. Targets: B +-.04, A +-.05, about 2.5 to 4 times the Bible-only extremes.
| gate | copy | bar |
|---|---|---|
| 1 | shuffled copy called "below natural" or "above natural" | <= 10 |
| 2 | below plant called "below natural" | >= 900 |
| 3 | the same plant called "natural-like" | <= 100 |
| 4 | above plant called "above natural" | >= 900 |
| 5 | the same plant called "natural-like" | <= 100 |
Each gate is run for E_first (plants on first words) and E_last (plants on last words). Dry run on ZL3b-B, 200 copies (plants only): all plant calls 200 of 200 (one 199), calibrated E -.0400 / +.0400, s .30 to .33 (below) and .057 (above), shuffled copies outside natural 1 of 200.

## Controls (Bible only)
| control | bar |
|---|---|
| 57 reference stretches, leave one language out, called outside natural (either side) | <= 9 |
| 57 reference stretches called "natural-like" | >= 44 |
| 38 held-out stretches called outside natural against the 57 | <= 6 |
| 38 held-out stretches called "natural-like" | >= 29 |
Per cell and statistic. Bars are the task row's. Pilot (Bible only, both B cells): outside 0 of 57 and 0 of 38 in all; natural-like 50, 49, 48, 50 of 57; held-out 34, 29, 31, 33 of 38. IT2a-B last stands exactly at the bar (29); the run is deterministic, so the final count is the same.

## Determinism
`python -I` rerun of the gate and control files, byte-identical, at most 2 processes at once.

## Beside (no verdict)
1. Paragraph-first lines removed (a line opening a paragraph at @ or *, or the first P line of a page): E_first and E_last on the rest, same p, same natural ranges, all four cells. Tokens of removed lines stay in the cell for the one-off flags and the shuffle.
2. T652's medieval manuscripts with real lines (V02 V06 V17 V19 VA VC, D1 to D4, P1, H1 to H13), read by `t942_medieval.py` from the T652 sources, refused unless all 202 file hashes equal `results/t652/SHA256SUMS` (hashes recorded in `medieval_hashes.txt`). Each witness is its own cell; blocks are pages; the first line of a block and pilcrow lines are set aside; a first word that continues the line above (explicit mark, joined, or rare, as T652 filters) is dropped with the fragment it completes and the two lines leave E_first or E_last. Report E_first, E_last, null sd and p per witness, and whether the sign and size sit inside the Bible range at the Voynich B size. Long = at least 1,000 eligible lines for both statistics. The only natural lines with real scribes; no call is made.
Not run: other line-length cutoffs, other expectation bases, other word-position slots.

## Caveats
The expectation uses word length in letters, not glyphs. The author had seen only T936 and T940 manuscript numbers; no hapax statistic was computed on any Voynich or medieval text before this plan. The rule, plants and bars were set from Bible-only and plants-only runs. The medieval arm reuses T652's source filters unchanged and does not recover splits T652 did not flag.
