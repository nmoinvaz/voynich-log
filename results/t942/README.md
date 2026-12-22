# T942: do one-off words gather at line starts or ends beyond their length? (#545)

**Answer: supported, at both edges.** In both B readings the first and last words of a line are one-off types (count 1 in the cell) more often than their length predicts: E_first +.068 and E_last +.106 to +.113, against a wrapped-Bible maximum of .015. All B gates and Bible controls passed, the `python -I` rerun was byte-identical, and the plan hash matched at scoring. Real medieval lines share the last-word excess (all 15 long witnesses positive) but not the first-word one.

Plan and rule: `plan.md` (hash in `plan.sha256`, committed before any manuscript E). Scripts: `scripts/t942_hapax.py`, `scripts/t942_medieval.py`. Graph: `t942.svg` from `scripts/t942_graph.py`.

## Result

E = mean over lines of 3+ words of (edge word is a one-off) minus (share of one-offs among the cell's tokens of that word length).

| Cell | Stat | Lines | E | null sd | p_high | Bible min / q05 / q95 / max | Call |
|---|---|---|---|---|---|---|---|
| IT2a-B | first | 2,437 | +.0683 | .0060 | .001 | -.0114 / -.0090 / +.0096 / +.0110 | above natural |
| IT2a-B | last | 2,437 | +.1062 | .0061 | .001 | -.0110 / -.0072 / +.0048 / +.0076 | above natural |
| ZL3b-B | first | 2,439 | +.0685 | .0059 | .001 | -.0088 / -.0065 / +.0074 / +.0151 | above natural |
| ZL3b-B | last | 2,439 | +.1125 | .0060 | .001 | -.0084 / -.0058 / +.0103 / +.0144 | above natural |
| IT2a-A (info) | first | 1,515 | +.0430 | .0084 | .001 | -.0139 / -.0104 / +.0098 / +.0121 | above natural |
| IT2a-A (info) | last | 1,515 | +.0771 | .0082 | .001 | -.0109 / -.0077 / +.0111 / +.0162 | above natural |
| ZL3b-A (info) | first | 1,514 | +.0354 | .0081 | .001 | -.0097 / -.0080 / +.0099 / +.0163 | above natural |
| ZL3b-A (info) | last | 1,514 | +.0802 | .0080 | .001 | -.0152 / -.0096 / +.0120 / +.0150 | above natural |

Verdict rule: E_first and E_last are each above natural with the same sign in both B readings, so SUPPORTED. The Bible's own spread is about .015; the smallest manuscript E is 4.5 times that. Both statistics read the same way in all four cells.

## Acceptance

| Check | Bar | Result |
|---|---|---|
| Shuffled lexicon called outside natural (B, 4 rows) | <= 10 of 1,000 | 1, 0, 2, 3 |
| Below plant (E -.04) called below natural (B) | >= 900 | 1,000 in all four |
| Same plant called natural-like (B) | <= 100 | 0 in all four |
| Above plant (E +.04) called above natural (B) | >= 900 | 998, 999, 1,000, 998 |
| Same plant called natural-like (B) | <= 100 | 0 in all four |
| Bible reference stretches outside natural / natural-like (B, of 57) | <= 9 / >= 44 | 0 / 48 to 50 |
| Bible held-out stretches outside natural / natural-like (B, of 38) | <= 6 / >= 29 | 0 / 29 to 34 |
| `python -I` rerun of gate and control files | identical | 8 of 8 |
| A cells (info only) | same bars | all pass |

IT2a-B last stands exactly at the held-out natural-like bar (29 of 29). A's plants (E ±.05) hit 989 to 1,000 of 1,000.

## Beside (no verdict)

**Paragraph-first lines removed** (about 90 lines per B cell, 142 per A cell; their tokens stay in the one-off flags). The effect does not depend on opening lines.

| Cell | E_first | Call | E_last | Call |
|---|---|---|---|---|
| IT2a-B | +.0591 | above natural | +.1037 | above natural |
| ZL3b-B | +.0607 | above natural | +.1089 | above natural |
| IT2a-A (info) | +.0210 | undecided (p_high .005) | +.0742 | above natural |
| ZL3b-A (info) | +.0126 | undecided (p_high .060) | +.0788 | above natural |

A's first-word excess shrinks to the Bible range once paragraph openings go; B's drops by .008 to .010 and stays well outside.

**Medieval manuscripts as a second natural arm** (real lines, T652 sources, 202 of 202 file hashes equal `results/t652/SHA256SUMS`, copy in `medieval_hashes.txt`). 15 witnesses have 1,000+ eligible lines for both statistics.

| Statistic | Long witnesses positive | p_high <= .0025 | Range of E | Above the Bible B maximum (.0144 to .0151) |
|---|---|---|---|---|
| E_last | 15 of 15 | 12 | +.002 to +.116 | 13 |
| E_first | 2 of 15 | 0 | -.044 to +.007 | 0 |

Nine long witnesses read significantly below the null at the first word (p_low <= .0025; all H witnesses with 4,000+ lines, among others). So a one-off excess at the line end is ordinary on real lines, up to +.116 (H3). A one-off excess at the line start is not seen in any medieval witness; Voynich B's +.068 has no medieval counterpart here. Per witness values are in `medieval.csv` (24 witnesses, short ones included with their counts).

## What ran

| Step | Exit |
|---|---|
| reader check, natref (Bible only), dry run (200 copies, plants and Bible only), controls pilot | 0 |
| gates x 4, controls x 4 (committed a6ac5e10 before any manuscript E) | 0 |
| `-I` rerun of gates and controls (2 at a time), det | 0 |
| score, beside, medieval, graph | 0 |

## Deviations

* Plant sizes (B ±.04, A ±.05) were set from a plants-only dry run and the Bible-only range before any manuscript E; they are 2.5 to 4 times the Bible extremes. Bars are the task row's.
* The coordinator's verdict fix (B decides, A information only) is in `plan.md`.
* The author had read T936's and T940's manuscript numbers but no hapax statistic on any Voynich or medieval text before the plan. The guess on file was a positive E_first and little at the last word; the last word turned out stronger.
* IT2a-B last held-out natural-like count equals its bar (29); it passed.
* The medieval sources were not in `dl`. They were copied from another session's scratchpad and hash-verified before use.
* The `-I` rerun ran two at a time; gates and controls ran four.
* Medieval arm reuses T652's source filters unchanged and does not recover splits T652 did not flag.

## Caveats

* Wrapped Bible has no real line layout, so the Bible range is a no-line-effect range. The medieval arm shows real lines do produce a last-word excess, so the last-word result says little about the Voynich beyond what a scribe's line end does elsewhere.
* A one-off at a line edge can come from a damaged, cut or unusual word as well as a rare one. This run does not separate those.
* Word length is in letters, not glyphs.
