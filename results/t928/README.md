# T928: are the common words as free on their left side as natural function words? (#531)

**Answer: supported.** In both B readings L = X_common - X_rare is -.121 (IT2a-B) and -.113 (ZL3b-B), under the smallest of 57 Bible stretches (+.057, +.059) with p_low .001. Natural text is the other way in 57 of 57 stretches. The manuscript's common words have fewer distinct left neighbors than a shuffle would give (X_common -.14), while its rare words sit at the shuffle value (X_rare -.02). In Bible text common words are near the shuffle (-.15) and rare words far under it (-.36). All B gates and Bible controls passed, the `python -I` rerun was byte-identical, and the plan hash matched at scoring.

Plan and rule: `plan.md` (hash in `plan.sha256`, committed before the gate run). Script: `scripts/t928_leftnbr.py`. Graph: `t928.svg` from `scripts/t928_graph.py`.

## Result

| Cell | Words | X_common | X_rare | L | p_low | Bible min / q05 | Call |
|---|---|---|---|---|---|---|---|
| IT2a-B | 22,797 | -.144 | -.023 | -.121 | .001 | .057 / .089 | below natural |
| ZL3b-B | 23,002 | -.136 | -.023 | -.113 | .001 | .059 / .088 | below natural |
| IT2a-A | 11,081 | -.054 | -.019 | -.034 | .002 | -.014 / .009 | below natural (info) |
| ZL3b-A | 11,194 | -.075 | -.022 | -.053 | .001 | -.032 / .009 | below natural (info) |

Right-neighbor L (report only): -.117 and -.114 (B), -.074 and -.077 (A). The right side is flat in Bible text (median +.003), so the manuscript's right side also differs from natural.

## Acceptance

| Check | Bar | Result |
|---|---|---|
| Shuffled copy called below natural (B) | <= 10 of 1,000 | 1, 2 |
| Rare-restricted plant L +.18 called natural-like (B) | >= 900 | 1,000, 1,000 |
| Common-restricted plant L -.06 called below natural (B) | >= 900 | 1,000, 999 |
| Same plant called natural-like (B) | <= 100 | 0, 0 |
| Bible reference stretches below natural / natural-like (B, of 57) | <= 6 / >= 48 | 0 / 53, 0 / 53 |
| Bible held-out stretches below natural / natural-like (B, of 38) | <= 6 / >= 30 | 0 / 33, 0 / 33 |
| `python -I` rerun of gate and control files | identical | 8 of 8 |
| A cells (info only) | same bars | all pass |

Calibrated plants reached L +.1800 to +.1806 and -.0595 to -.0602. Shuffled L has mean -.001 and sd .008 to .009 in B; the null 0.25th percentile is -.025.

## Beside (no verdict)

| Text | L (left) | Call at ZL3b-B's range |
|---|---|---|
| Timm, 20 texts | -.103 to -.024 | 18 below natural, 2 undecided |
| Naibbe | -.023 | below natural |
| Dante verse | +.227 | natural-like |

Timm's generator and the Naibbe cipher also fall under the Bible minimum, so this sign does not separate the manuscript from them. Timm's deepest text (-.103) is close to the manuscript's -.113 and -.121.

## What ran

| Step | Exit |
|---|---|
| reader, dry (200 copies, plants and Bible only), controls pilot | 0 |
| gates x 4, controls x 4 (committed 523614a4 before any manuscript L) | 0 |
| `-I` rerun of gates and controls, det | 0 |
| score, beside, graph | 0 |

## Deviations

* The plan as filed fixed the common-restricted plant at L = 0 with a conditional bar. The coordinator required a fixed size and bar. A plant at 0 is the shuffle value and reads undecided, so the plant went to L -.06, from a plants-only pilot (a first pilot at -.15 passed trivially). The pilot also moved the Bible bars for natural-like calls from 50 to 48 of 57 and from 33 to 30 of 38, because the held-out positions came in at exactly 33. All were set before any manuscript L.
* An L at the shuffle value is undecided by this rule (p_low <= .0025 needs L <= about -.025 in B). The manuscript's L is well past that.
* The Bible reference is rebuilt at each cell's size (11,081 to 23,002 words). A's Bible range reaches below 0 (min -.03).
* The first beside run used 300 shuffles, which cannot reach p .0025 (floor .0033), so all Timm texts read undecided. I reran it with 1,000 shuffles after the gates were committed. Only the reran file is kept.
* Not run: bands 21 to 100, hands (the parse has no hand labels).
* Dry-run pilot files were scratch and are not in the repo.
