# T974: does the Voynich rank-frequency curve bend as natural ones do? (#577)

**Undecided.** In ZL3b-B the head is flatter than the body by C = -0.706 (band -0.758 to -0.625), just past the natural minimum of -0.685, but the band straddles that edge. In IT2a-B C = -0.678 sits just inside the natural minimum (-0.683). Both A cells are well inside the natural range. All B gates and the determinism rerun passed.

## Results
| Cell | tokens | types | C | 95% band | natural min / max (texts) | call |
|---|---|---|---|---|---|---|
| ZL3b-B | 22,782 | 4,876 | -0.7055 | -0.7584 to -0.6248 | -0.6846 / +0.1962 (28) | undecided |
| IT2a-B | 22,584 | 4,932 | -0.6777 | -0.7377 to -0.5898 | -0.6825 / +0.1928 (28) | natural-like |
| ZL3b-A | 10,672 | 3,398 | -0.2327 | -0.2857 to -0.1229 | -0.6759 / +0.2323 (31) | natural-like |
| IT2a-A | 10,534 | 3,468 | -0.1795 | -0.2368 to -0.0661 | -0.6736 / +0.2358 (32) | natural-like |

Verdict rule: B decides; supported needs both B bands wholly outside the range in one direction, refuted needs both points inside; otherwise undecided. B calls are undecided and natural-like, so the verdict is undecided.

The natural minimum comes from the French Bible (-0.685); the next texts are Dutch (-0.59) and H1 (-0.52). The natural range is wide (-0.68 to +0.20), so the head-flat side leaves room only at its very edge. The flat-head side of the test has weaker power: the flatten plant is called below natural in about 854 of 1,000 (866 IT2a-B, 842 ZL3b-B; 721 and 708 in A), against 1,000 of 1,000 on the steep-head side.

![C per cell](t974.svg)

## Acceptance
| Check | Result |
|---|---|
| Natural texts bootstrapped, outside their leave-one-text-out range (bar 2) | 2 of 28 (IT2a-B), 2 of 28 (ZL3b-B): pass |
| Word-shuffled natural texts outside (bar 2) | 2 of 28, 2 of 28: pass |
| Flatten plant called below natural (bar 827 of 1,000) | 866 (IT2a-B), 842 (ZL3b-B): pass |
| Flatten plant natural-like (bar 100) | 36, 36: pass |
| Steepen plant called above natural (bar 900) | 1,000, 1,000: pass |
| Steepen plant natural-like (bar 100) | 0, 0: pass |
| `-I` rerun of natural and gate files | 8 of 8 identical: pass |
| A cells (information) | flatten 721 and 708 of 1,000, below 827: info-FAIL; every other row passes |

## Beside (no verdict; `beside.csv`)
| Part | ZL3b-B | IT2a-B | A cells |
|---|---|---|---|
| ranks 1 to 5 as the head | -0.755, natural-like | -0.712, natural-like | natural-like |
| glyph curve (ranks 6 to 20 minus 1 to 5) | -2.18, below natural | -2.14, below natural | natural-like |
| types merged to cores | -0.781, natural-like | -0.785, natural-like | natural-like |

The ranks 1 to 5 and core rows each use their own natural range (computed with the same head and body). Glyph types are 22 to 26 in a cell, so the glyph rows compare a 20-rank curve of a small alphabet with natural-text letters.

## What ran
| Step | Command | Exit |
|---|---|---|
| natural, 4 cells | `t974_zipfshape.py natural 0..3` | 0 |
| gates, 4 cells, 1,000 copies | `t974_zipfshape.py gates 0..3`, merge | 0 |
| `-I` rerun, 2 at a time | natural 0..3, gates 0..3 with `python -I`, `det` | 0, 8 of 8 identical |
| score, beside | `t974_zipfshape.py score`, `beside` | 0 |
| graph | `t974_graph.py results/t974` | 0 |

Raw files are in `results/t974/` on branch `runs/i577-t974`. Plan, natural range and gates were committed (7a7e922b) before any manuscript C was computed.

## Deviations
* A sorted head cannot flatten past s_head = 0, so C >= s_body for a flattened head. The filed flatten gate (900 of 1,000) was unreachable in natural-only dry runs (best plants 61 to 84%; Arabic, Croatian, Czech, Hebrew and Polish bases never reach the lower edge). Bar set to 827 from the dry run's pooled k = 854: floor(k - 2.33 sqrt(k (1 - k/1000))); fresh-seed check 869 and 836. Coordinator ruling, set before any manuscript C.
* The flatten plant also steepens the body ((300/r)^.25 on ranks 11 to 300), which the filed rule did not name. The plant sizes were set from natural-only dry runs.
* The first `beside` run used the main-range natural C for the ranks 1 to 5 and glyph parts. Found and fixed after the verdict; verdict inputs (`scores.csv`) are byte-identical after the fix.

## Caveats
* Natural texts are cut by one stretch each at B size; only 8 of 24 medieval witnesses reach 22.6k tokens. Bibles are translations and differ in how many function words they split.
* Head ranks 1 to 10 depend on function words and orthography, so natural C varies widely.
* A shuffled word copy keeps the type counts, so gate 2 tests the bootstrap only.
