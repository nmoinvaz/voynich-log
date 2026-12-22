# T921: do rare words burst more than common words? (#524)

**Answer: refuted.** In both B readings S = X_rare - X_common is -.80 (IT2a-B) and -.72 (ZL3b-B), at or below the 95th percentile of the Bible stretches (+.008, +.012) and far under the Bible maximum (+.117, +.122). The Voynich's common words burst more than its rare words, as natural text does, not less. All B gates and Bible controls passed, the `python -I` rerun was byte-identical, and the plan hash matched at scoring.

Plan and rule: `plan.md` (hash in `plan.sha256`, committed before the gate run). Script: `scripts/t921_burst.py`. Graph: `t921.svg` from `scripts/t921_graph.py`.

## Result

| Cell | Words | X_common | X_rare | S | p_high | Bible max / q95 | Call |
|---|---|---|---|---|---|---|---|
| IT2a-B | 22,700 | .923 | .120 | -.804 | 1.000 | .117 / .008 | natural-like |
| ZL3b-B | 23,000 | .847 | .125 | -.722 | 1.000 | .122 / .012 | natural-like |
| IT2a-A | 11,000 | .579 | .147 | -.433 | 1.000 | .125 / .068 | natural-like (info) |
| ZL3b-A | 11,100 | .577 | .126 | -.451 | 1.000 | .129 / .063 | natural-like (info) |

Bible S per cell: median -.11 (A) and -.21 (B), 5th percentile -.84 to -.89, positive in 4 to 13 of 57. Both manuscript readings sit inside that range.

Outside the verdict: both parts of S are lower than the pilot's Bible medians for X_rare (.28 to .30) and higher for X_common (A .46, B .58). Common words burst more than in Bible text and rare words burst less. Only S was tested.

## Acceptance

| Check | Bar | Result |
|---|---|---|
| Shuffled copy called above, B | <= 10 of 1,000 | 0, 0 |
| Rare-burst plant (S +.25) called above, B | >= 900 | 1,000, 1,000 |
| Common-burst plant called above, B | <= 100 | 0, 0 |
| Common-burst plant called natural-like, B | >= 900 | 1,000, 1,000 |
| Bible reference stretches called above, B (57) | <= 6 | 1, 1 |
| Bible held-out stretches called above, B (38) | <= 6 | 0, 0 |
| `python -I` rerun of gate and control files | identical | 8 of 8 |
| A cells (info only) | same bars | all pass |

Info: shuffled copies called natural-like in 641 (IT2a-B) and 678 (ZL3b-B) of 1,000, 982 and 983 in A. Calibrated plants reached S .245 to .257 and X_common .494 to .506. Shuffled S has sd .022 (B) and .031 to .032 (A).

## Beside (no verdict)

| Text | S | Call at ZL3b-B's range |
|---|---|---|
| Timm, 20 texts | -1.84 to -.13 | all natural-like |
| Naibbe | +.012 | undecided (X_common and X_rare both near 0) |
| Dante verse | -.040 | natural-like |

## What ran

| Step | Exit |
|---|---|
| reader, dry (200 copies, plants and Bible only), controls pilot | 0 |
| gates x 4, controls x 4 (committed d4a9fea6 before any manuscript S) | 0 |
| `-I` rerun of gates and controls, det | 0 |
| score, beside, graph | 0 |

## Deviations

* The shuffle expectation of the Fano factor is the exact formula, not 200 shuffles. Shuffled copies of each cell give mean S -.0004 to +.0019, which agrees with it. I did not run a separate 200-shuffle comparison.
* The first plan idea of a "shuffled copy called natural-like >= 900" gate was dropped after the 200-copy dry run: B shuffled S has sd .022 against a q95 near .01, so only 64 to 70% read natural-like. The shuffled count is info. A common-burst plant called natural-like (>= 900) replaced it as the reachability gate. Both changes came from plants and Bible only, before the freeze.
* The Bible reference is rebuilt at each cell's size (11,000 to 23,000 words), not the T859 sizes of 11,200 and 23,000. Reference = positions .05, .45, .85 (57); the 38 stretches at .25 and .65 are a held-out control, which was added after the pilot.
* Plant sizes (S +.25, X_common +.5, home span 5 windows) were set from the Bible pilot's natural range before any manuscript S. No bars changed after the freeze.
* Manuscript calls use the maximum of all 57 stretches, since a manuscript cell has no language to leave out. Controls use leave-one-language-out.
* Beside covers Timm, Naibbe and Dante only, at ZL3b-B's size, with 300 shuffles. Dante starts at line 400. Not run: bands 21 to 100, windows 50 and 200, Pliny (no parsed local text), hands (the parse has no hand labels).
* Dry-run pilot files were scratch and are not in the repo.
