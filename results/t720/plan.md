# T720 plan: items 6 and 10 by hand, bars scaled to the plants

Written before any gate run and before any per-hand item value was looked at. Nothing is committed from this sprite; `ORDER.md` records
file hashes and times. Disclosure: before writing this I read T692's stored score tables (`results/t692/score_tables.md`) while reading its
files, so the per-hand values T692 logged are known to the writer. They are the reproduction targets and cannot be unseen. The values this
run computes are written to files that are not opened until the gate result is appended below, and the reproduction step prints only equal / not equal.

## Hypothesis, favor, refutation

- Hypothesis: T692 could not gate items 6 and 10 per hand because its bar was the pooled bar. With the bar scaled to the plant, each hand can be tested.
- Favors "shared" (the writing system): at least two of hands 1, 2, 3 pass the gate for the item and every one that passes is present.
- Favors "one hand's" (a scribe's habit): exactly one testable hand is present.
- Strongest alternative to a "not present" call: low power in a hand (a third of the pairs). The gate decides what a miss may mean.
- Refutes the hypothesis (a scaled bar makes each hand testable): fewer than two of hands 1, 2, 3 pass the gate for the item. That outcome is reported as "untestable", not as an absence.
- Cannot decide: the same untestable case. Hand 5 and the A pages of other hands (group A-1, cell 3A) are descriptive: gated and scored, left out of the verdict.

## Hands, cells, readings (as T692)

ZL3b-n primary, IT2a-n beside. Hand = the page's `$H` in ZL3b (`t459_hands.page_info`) for both readings; f115r and pages without a hand left out.
Lines = T389's pooled line list (`t328_gap_junction.lines`) cut by page, via `t692_common.by_hand`. Groups 1, 2, 3, 5, A-1 ($L=A and hand not 1).
Verdict hands: 1, 2, 3. Item 6 uses every line of a hand (A and B). Item 10 cells are (hand, layout) with 151+ words of 2+ glyphs: 1A, 2B, 3B are
verdict cells (hand 3's verdict cell is its B text); 3A (= group A-1), 5B are descriptive. A hand with no verdict cell for an item is not a verdict hand for it.

## Statistics, functions (T389's, unchanged)

| Item | Function | Value of a text | Item's own pooled bar (beside, as T692 reported) |
|---|---|---|---|
| 6 vertical echo | `t358_vertical_echo.measure(lines, Random(358))` as `t389_panel.item6` (1,000 permutations) | peak = O/E(d=0) minus mean O/E(d=+-2) | peak >= .05 and z(d=0) >= 4 |
| 10 end lock | `t402_end_lock.windows(words, Random(402))` per layout | mean P(final given last glyph) over 200 windows of 150 words of 2+ glyphs | value >= .777 (min over A, B) |

## The scaled bar (the rule)

For each hand (item 6) or cell (item 10): 20 unplanted bases of that hand are built; the item's value is taken on each; the bar is the 95th percentile of
those 20 values (linear interpolation between order statistics, as `numpy.percentile` default; one-sided). A text's value is present if it is strictly above the bar.
Value for item 6 = the peak (the plant's own scale). z at d=0 is recorded on the same texts and reported as an exploratory second statistic, never in the verdict.
Gate: the hand's half plant (20 planted texts, each built on one of the 20 bases) is present in at least 16 of 20, else the hand is untestable for that item.
Real value: the hand's own text measured the same way; present if above the same bar.

Per item: shared if every testable verdict hand (at least two) is present; one hand's if exactly one testable hand is present; untestable if fewer than two verdict hands pass the
gate; else mixed (this includes zero present among two or more testable, which is labeled "absent in all testable hands" under mixed).

## Bases and plants

- Item 6, exactly as T692: base = the hand's lines with words from the second on shuffled within (page, fifth of the line), first words kept (`t692_gate.shuffled_base`);
  plant = T549's `plant_echo` on the base with `frac` chosen per hand and reading by `t692_gate.calibrate` to add half the pooled ZL peak (+.02645) to the peak.
  Seeds: base 720000+i, half plant 721000+i, exploratory full plant 722000+i (i = 0..19); calibration seeds as T692's (691000-691002). The per-hand fracs must equal T692's logged ones (reproduction).
- Item 10: base = each word of the cell's 2+ glyph words has its glyphs shuffled inside the word (uniform random permutation; a two-glyph word keeps its spelling half the time). Plant = the original spelling
  restored for a share q of the words (each word independently, probability q). The statistic is `windows` per layout, `Random(402)` fresh each call, scored against that layout's own base.
  q is set per layout (A, B) on the pooled ZL layout text so that the planted value is halfway between the base value (mean of 5 bases) and the logged value (T389: A .7768, B .8099), by bisection (14 steps),
  and the same q is used for every hand cell of that layout in both readings. Seeds: base shuffles 720100+i, restore draws 721100+i, calibration bases 720900-720904.
- Exploratory E1 (item 6 only, not the rule, labeled so): the full pooled effect (+.0529) planted, same bars. It is added because the half plant is expected to fail (below).

## Calibration check on the pooled text (stop and report if it fails)

Item 6: the pooled ZL text's planted value (`measure` peak, mean over 6 bases, seeds 720500-720505 for bases and 721500-721505 for plants, the frac from `calibrate(pooled, +.02645)`) must be within 10%
of halfway between the base value (mean `measure` peak of the same 6 bases) and the logged .0529. Item 10: for each layout the planted pooled value must be within 10% of halfway
between the base and the logged value; also stop if the real pooled values differ from T389's (item 6 peak .053, z 7.1; item 10 A .777 / B .810, min .777).

## Expected detection with the scaled bar (written before any gate run)

Computed from T692's synthetic gate rows (`results/t692/gate`: 20 unplanted and 20 half-plant texts per hand and reading, same construction, different seeds; no manuscript item value). Bar = 95th percentile of the 20
unplanted values; count = half-plant texts above it, of 20.

| Reading | Hand | Peak bar | Half present (peak) | z0 bar | Half present (z0) | Full plant present (peak) | Full present (z0) |
|---|---|---:|---:|---:|---:|---:|---:|
| ZL3b | 1 | .076 | 6 | 1.59 | 7 | 11 | 16 |
| ZL3b | 2 | .026 | 10 | 0.93 | 9 | 14 | 18 |
| ZL3b | 3 | .027 | 7 | 1.10 | 8 | 17 | 18 |
| ZL3b | 5 | .271 | 1 | 1.43 | 1 | - | - |
| ZL3b | A-1 | .078 | 6 | 1.31 | 2 | - | - |
| IT2a | 1 | .046 | 5 | 1.25 | 10 | 13 | 15 |
| IT2a | 2 | .038 | 6 | 0.62 | 13 | 16 | 20 |
| IT2a | 3 | .037 | 7 | 1.54 | 6 | 15 | 18 |
| IT2a | 5 | .263 | 3 | 1.55 | 3 | - | - |
| IT2a | A-1 | .200 | 3 | 1.96 | 3 | - | - |

Check that the design can pass: for item 6 it cannot, at the rule's half plant. The expected count is 5-10 of 20 in hands 1-3 (needs 16) because the peak's own spread
among unplanted bases (SD .03-.05) is about as large as the half effect (+.0265). The expected result for item 6 under the rule is therefore "untestable".
Even the full pooled effect reaches 16 of 20 only in some hands (peak 11-17; z0 15-20). So item 6 is expected to fail the gate as T692's did, with a different bar.
Item 10 is expected to pass: its unplanted bases differ little from one another (a within-word shuffle changes the 200-window mean by a few thousandths; recorded in the calibration section below), while the half plant moves the value by about a tenth.

## Beside

- The item's own pooled-bar call per hand as T692 reported it (item 6: peak >= .05 and z0 >= 4; item 10: >= .777), IT2a for every row.
- Item 6, hand 2 against hand 3's B text: peak difference (hand 2 minus hand 3 B) from `fast_peak` with a page bootstrap (1,000 draws per hand, pages resampled within each hand, 95% interval), and the `measure` peaks.
- Descriptive: page-bootstrap interval of each hand's real value (item 6: 500 draws of `fast_peak`; item 10: 200 draws, as T692).

## Checks

- Fixture (`t720_gate.py fixture`): per-hand line counts equal T668's; an item 10 base keeps every word's glyph multiset and length; the plant restores exactly the original spelling on the chosen words;
  q = 1 gives the real value, q = 0 gives the base; percentile helper equals `numpy.percentile` on a test vector; a mutated plant (`--mutate=plant`, q = 0 / frac 0) must fail the fixture.
- Reproduction: pooled ZL item values equal T389's logged ones; the per-hand real values equal T692's stored ones (peak, z0, n, item 10 values), checked by a script that prints only equal / not equal.

## Order

1. This file. 2. Fixture and reproduction (equal / not equal only). 3. Pooled calibration, recorded below. 4. Gate (all parts). 5. Gate table appended below, hashes in `ORDER.md`. 6. Score tables and the graph. 7. REPORT.md.

## Reproduction and pooled calibration (run before any gate; appended before any gate run)

Reproduction (`t720_real.py real`, prints equal / not equal only): items 6 and 10, ZL3b and IT2a, the pooled text and each of hands 1, 2, 3, 5, A-1 equal T692's stored score files in every
field (counts, peak, z0, exact-expectation peak, bootstrap interval, item 10 layout values). Pooled ZL: item 6 peak 0.0529, z0 7.12 (T389 .053, 7.1); item 10 A 0.7768, B 0.8099, min .7768 (T389 .777).
Fixture passed (`fixture.log`); the mutated plant failed it (`fixture_mutate_plant.log`). The first fixture run failed on a wrong constant in the percentile test (my arithmetic, not the code); fixed to a tie-free vector checked against `numpy.percentile` (325.85) and rerun.

### Item 6, pooled calibration: FAILED the rule's check (stop and report)

| Quantity | Value |
|---|---:|
| Logged pooled peak | +0.0529 |
| Base (mean `measure` peak of 6 pooled bases) | +0.0097 |
| Halfway between base and logged | +0.0313 |
| frac from `calibrate(pooled, +.02645)` (T692's method) | 0.0065 (added +0.0278 by exact expectation) |
| Planted pooled value (mean `measure` peak, 6 plants) | +0.0367 (each +0.022, +0.051, +0.052, +0.006, +0.047, +0.041) |
| Relative error to halfway | 17.3% (limit 10%) |

The rule says to stop and report. Item 6 is therefore not gated and not scored by hand in this run: no item 6 gate row is run and the item 6 real-value files are not opened.
Where the miss comes from (written here, not tested yet): the plant adds half the logged peak (+.0265) to whatever the base holds, as in T692; the 6 measured bases average +0.0097, not 0, so "halfway between base and logged" is +0.0313
and the planted value overshoots it. The spread of single bases is about .02, so the mean of 6 has a standard error near .008, larger than the 10% window (+-.003): the check as the rule words it cannot be passed reliably at this sample size.
A diagnostic on the pooled text with 20 bases follows (exploratory, labeled so; it changes nothing above).

### Item 10, pooled calibration: passed

| Layout | Real (logged) | Base (mean of 5) | Base SD over bases | Halfway | q | Planted | Within 10% of halfway |
|---|---:|---:|---:|---:|---:|---:|---|
| A | 0.7768 | 0.2633 | 0.0014 | 0.5200 | 0.705 | 0.5200 | yes |
| B | 0.8099 | 0.2385 | 0.0007 | 0.5242 | 0.702 | 0.5242 | yes |

Expected detection for item 10 (design check): the half plant lifts a layout's value by about +.26 above its base while the base value varies by under .002 between shuffles on the pooled text.
Small cells (728-852 words) have fewer windows to average and a larger spread; it is still expected to be far below +.26, so every cell should pass the gate at 20 of 20. The design can pass for item 10.
The item 10 gate runs next. Item 6 does not run.

## Gate result (appended before any observed per-hand value is opened)

Item 6 was not gated (pooled calibration failed, above). Item 10: 20 base and 20 half-plant texts per cell, q from the pooled calibration of the cell's layout, bar = 95th percentile of the 20 bases, present = strictly above. Cell 3A and A-1A are the same text (hand 3's A pages are the whole of group A-1 in ZL3b).

| Reading | Cell | Words | q | Base mean | Bar | Half-plant mean | Half present | Gate (rule) |
|---|---|---:|---:|---:|---:|---:|---:|---|
| ZL3b | 1A | 9956 | 0.705 | 0.2645 | 0.2662 | 0.5243 | 20 | testable |
| ZL3b | 2B | 10501 | 0.702 | 0.2473 | 0.2487 | 0.5343 | 20 | testable |
| ZL3b | 3A | 728 | 0.705 | 0.2413 | 0.2459 | 0.4964 | 20 | testable |
| ZL3b | 3B | 10594 | 0.702 | 0.2308 | 0.2325 | 0.5174 | 20 | testable |
| ZL3b | 5B | 852 | 0.702 | 0.2380 | 0.2413 | 0.5089 | 20 | testable |
| ZL3b | A-1A | 728 | 0.705 | 0.2413 | 0.2459 | 0.4964 | 20 | testable |
| IT2a | 1A | 10011 | 0.705 | 0.2635 | 0.2654 | 0.5246 | 20 | testable |
| IT2a | 2B | 10596 | 0.702 | 0.2470 | 0.2489 | 0.5330 | 20 | testable |
| IT2a | 3A | 719 | 0.705 | 0.2351 | 0.2401 | 0.4917 | 20 | testable |
| IT2a | 3B | 10687 | 0.702 | 0.2313 | 0.2336 | 0.5147 | 20 | testable |
| IT2a | 5B | 857 | 0.702 | 0.2415 | 0.2453 | 0.5071 | 20 | testable |
| IT2a | A-1A | 719 | 0.705 | 0.2351 | 0.2401 | 0.4917 | 20 | testable |

Every cell passes the gate (20 of 20). Verdict cells: 1A, 2B, 3B; the others are descriptive. The half plant lies far above every bar, as expected.

## Exploratory diagnostics (after the item 10 gate; labeled exploratory, none feeds a verdict)

Item 6, pooled ZL text, 15 more bases (seeds 723000-723014, plants 724000-724014, same frac .0065), `measure` peaks (`diag6_*.json`):

| Quantity | Value |
|---|---:|
| Base mean (SD over bases) | +.0061 (.0217) |
| Planted mean (SD) | +.0357 (.0210) |
| Planted minus base, paired (SD) | +.0296 (.0050) |
| Halfway between base and logged .0529 | +.0295 |
| Relative error of planted to halfway | 20.9% (limit 10%) |

Two causes. (1) The plant adds +.0296 by `measure` where the exact-expectation calibration aimed at +.0265 (about 12% high; standard error of the paired mean .0013). (2) The rule's check compares the planted value to a
halfway point that moves with the base mean (+.0061 here, whose standard error is .0056, consistent with zero). With a base of zero the planted value would sit at +.0296 against +.0265: still 11.7% off. A fix that would pass:
calibrate `frac` against the `measure` peak on paired bases and judge the paired added peak, not the planted value. That changes the rule, so it is left to the coordinator.

Item 10, control for the scaled bar: the first 40,000 words (2+ letters) of six Bibles against their own 20 within-word shuffles (`ctrl10.json`). All six real values clear their own bar:

| Bible | Real | Bar (95th of 20 shuffles) |
|---|---:|---:|
| Latin | .337 | .213 |
| Italian | .388 | .240 |
| German | .356 | .256 |
| English | .452 | .281 |
| French | .391 | .269 |
| Spanish | .359 | .259 |

So "present" against a within-word-shuffle bar is passed by plain languages too (their values .34-.45, the Voynich cells' .75-.82). The item 10 verdict below says every testable hand has an end lock above a shuffle. It does not say the hand reaches the item's .777 level.
