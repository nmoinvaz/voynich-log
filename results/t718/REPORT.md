# T718 report: items 1 and 3 by hand, with a plant and a bar scaled to it

Plan hash: `1f514892cdca0cef6127a3898bb0a1891ae42821c6548d678ab5f4c80c59f2ce` (plan.md with addenda 1 and 2, frozen before the IT2a gates and before any per-hand value). The ZL3b gates and calibrations were run by the sprite under addendum 1. Check on dh170: plan.sha256 matched, and the ZL3b 3/B item 3 gate cell rerun was byte-identical to the committed file. Per-hand values reproduce T689's `score_*.json` to 1e-9 for all five cells of both readings (`repro_hands_*.json`).

## Calls

| Reading | Item 1, word parts | Item 3, first glyph first |
|---|---|---|
| ZL3b | untestable (no calibrated plant in A or B; 0 hands pass) | **shared** (hands 1, 2, 3 all pass the gate and exceed their bar) |
| IT2a | untestable (no plant for hand 1; hands 2 and 3 detect 3 and 1 of 20) | untestable (only hand 2 passes: 19 of 20; hand 1 gets 15, hand 3 gets 14) |

Task verdict: **undecided** on ZL3b (item 3 has three testable hands, item 1 has none), **untestable** on IT2a (neither item has two testable hands).

Hand 2's low item 1 gain (+.18 ZL3b, +.22 IT2a) cannot be told from chance. Hand 2 never passes the item 1 gate, so the gain is not different from chance by the rule.

## Notes

* Scaled bars proved lenient in T719 and T720, where Bibles clear them. Read "above the bar" and "shared" here as not absent at the hand's own scale. They do not separate the manuscript from a natural-language text.
* ZL3b item 1 has no plant. The calibration missed the 10% check in A (planted / halfway 1.18 at the q floor of .005) and in B (1.44 at q .040). By the plan item 1 stops, no half plant is read, and the gate is false. The same holds for IT2a A (planted / halfway 4.19). IT2a B calibrated (q .042) but its expected chance of 16 of 20 was 0.00, and the gate confirmed it (3/20 and 1/20).
* IT2a item 3 hands 1/A and 3/B are above their bars but fail the gate (15 and 14 of 20), so no call is made for them. Expected chance of passing was .78 and 1.00 (cell scale). Hand 3's shortfall is larger than the expectation allowed for.
* Hands 5 (B) and 3 (A) are descriptive and fall below their bars in both readings, items 1 and 3.
* Exploratory: hand 2 without quire M keeps its item 3 z above its own bar (ZL3b 5.35 against 0.83, IT2a 5.16 against 1.27). Its item 1 gain stays below the pooled-plan bar of hand 2 in ZL3b (+0.61 against +0.75) and rises above it in IT2a (+0.90 against +0.24), but item 1 fails the gate for hand 2, so neither is a call. Quire M alone has item 1 gain below all 20 size-matched draws of hand 3's B pages (+0.08 against a median +0.76 in ZL3b, +0.07 against +0.83 in IT2a), and item 3 z below 16 of 20 draws (4.44 against 5.83, 4.82 against 5.53). Twenty draws make these descriptive.


## ZL3b: calibration of the half plant on the pooled text

| Item | Language | Logged pooled | Base mean | Halfway | Planted mean | Planted / halfway | q | Checks | Within 10% |
|---|---|---|---|---|---|---|---|---|---|
| 1 | A | 0.8482965169933885 | +1.165 | +1.007 | +1.190 | 1.182 | 0.005 | 3 | no |
| 1 | B | 0.5412274389477061 | -0.055 | +0.243 | +0.350 | 1.441 | 0.040 | 3 | no |
| 3 | A | 6.0441855742728405 | +0.106 | +3.075 | +3.106 | 1.010 | 0.516 | 2 | yes |
| 3 | B | 11.786554719428628 | +0.064 | +5.925 | +5.811 | 0.981 | 0.261 | 1 | yes |

## ZL3b: item 1, word parts (T219 gain)

| Cell | Adjacent pairs | Value | Scaled bar (95th pct of 20 bases) | Half plant above the bar | Gate (16 of 20) | Value against the bar | T225 best cell | T689 pooled-bar call positive |
|---|---|---|---|---|---|---|---|---|
| 1/A | 8970 | +0.55 | +4.53 | no calibrated plant | fail | below (no call) | a2b1 +0.112 | yes |
| 2/B | 9546 | +0.18 | +0.75 | no calibrated plant | fail | below (no call) | a1b1 +0.218 | no |
| 3/B | 9793 | +0.74 | +8.02 | no calibrated plant | fail | below (no call) | a1b1 +0.205 | yes |
| 5/B | 777 | +5.54 | +11.98 | descriptive | — | below (no call) | a1b2 +0.079 | yes |
| 3/A | 667 | +6.00 | +18.09 | descriptive | — | below (no call) | a2b2 +0.113 | yes |

**Call: untestable**

## ZL3b: item 3, first glyph first (z end to first glyph given rest)

| Cell | Adjacent pairs | Value | Scaled bar (95th pct of 20 bases) | Half plant above the bar | Gate (16 of 20) | Value against the bar | Reverse z | T689 pooled-bar call positive |
|---|---|---|---|---|---|---|---|---|
| 1/A | 8970 | +6.67 | +0.91 | 20/20 | pass | above | 2.86 | yes |
| 2/B | 9546 | +7.61 | +1.93 | 18/20 | pass | above | 4.55 | yes |
| 3/B | 9793 | +8.64 | +1.21 | 17/20 | pass | above | 3.29 | yes |
| 5/B | 777 | +1.19 | +1.31 | descriptive | — | below (no call) | -0.85 | no |
| 3/A | 667 | -0.18 | +0.84 | descriptive | — | below (no call) | -0.20 | no |

**Call: shared**

## ZL3b: quire M (exploratory)

| Reading of hand 2 | Words | Item 1 gain | Bar: hand 2's | Bar: own 20 bases | Item 3 z | Bar: hand 2's | Bar: own 20 bases |
|---|---|---|---|---|---|---|---|
| without quire M | 3987 | +0.61 | +0.75 | +20.74 | 5.35 | 1.93 | 0.83 |

| Quire M (hand 2) | Words | Value | Median of 20 size-matched draws of hand 3 B | Draws at or above M |
|---|---|---|---|---|
| item 1 gain | 6786 | +0.08 | +0.76 | 20/20 |
| item 3 z | 6786 | 4.44 | 5.83 | 16/20 |

## IT2a: calibration of the half plant on the pooled text

| Item | Language | Logged pooled | Base mean | Halfway | Planted mean | Planted / halfway | q | Checks | Within 10% |
|---|---|---|---|---|---|---|---|---|---|
| 1 | A | 0.65 | +1.606 | +1.128 | +4.725 | 4.189 | 0.198 | 3 | no |
| 1 | B | 0.43 | -0.101 | +0.165 | +0.161 | 0.980 | 0.042 | 1 | yes |
| 3 | A | 5.76 | +0.112 | +2.936 | +3.207 | 1.092 | 0.518 | 1 | yes |
| 3 | B | 11.12 | -0.106 | +5.507 | +5.569 | 1.011 | 0.257 | 1 | yes |

## IT2a: item 1, word parts (T219 gain)

| Cell | Adjacent pairs | Value | Scaled bar (95th pct of 20 bases) | Half plant above the bar | Gate (16 of 20) | Value against the bar | T225 best cell | T689 pooled-bar call positive |
|---|---|---|---|---|---|---|---|---|
| 1/A | 8872 | +0.41 | +17.87 | no calibrated plant | fail | below (no call) | a2b1 +0.123 | yes |
| 2/B | 9476 | +0.22 | +0.24 | 3/20 | fail | below (no call) | a1b1 +0.219 | no |
| 3/B | 9676 | +0.87 | +3.20 | 1/20 | fail | below (no call) | a1b1 +0.197 | yes |
| 5/B | 780 | +4.35 | +13.12 | descriptive | — | below (no call) | a1b2 +0.104 | yes |
| 3/A | 652 | +5.12 | +238.12 | descriptive | — | below (no call) | a2b2 +0.088 | yes |

**Call: untestable**

## IT2a: item 3, first glyph first (z end to first glyph given rest)

| Cell | Adjacent pairs | Value | Scaled bar (95th pct of 20 bases) | Half plant above the bar | Gate (16 of 20) | Value against the bar | Reverse z | T689 pooled-bar call positive |
|---|---|---|---|---|---|---|---|---|
| 1/A | 8872 | +5.29 | +1.67 | 15/20 | fail | above (no call) | 2.77 | yes |
| 2/B | 9476 | +7.58 | +1.09 | 19/20 | pass | above | 4.05 | yes |
| 3/B | 9676 | +7.22 | +1.96 | 14/20 | fail | above (no call) | 3.83 | yes |
| 5/B | 780 | +1.30 | +1.65 | descriptive | — | below (no call) | -0.90 | no |
| 3/A | 652 | -1.22 | +1.68 | descriptive | — | below (no call) | -1.83 | no |

**Call: untestable**

## IT2a: quire M (exploratory)

| Reading of hand 2 | Words | Item 1 gain | Bar: hand 2's | Bar: own 20 bases | Item 3 z | Bar: hand 2's | Bar: own 20 bases |
|---|---|---|---|---|---|---|---|
| without quire M | 3931 | +0.90 | +0.24 | +6.04 | 5.16 | 1.09 | 1.27 |

| Quire M (hand 2) | Words | Value | Median of 20 size-matched draws of hand 3 B | Draws at or above M |
|---|---|---|---|---|
| item 1 gain | 6773 | +0.07 | +0.83 | 20/20 |
| item 3 z | 6773 | 4.82 | 5.53 | 16/20 |

