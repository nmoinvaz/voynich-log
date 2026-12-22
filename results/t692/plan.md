# T692 plan: are items 6 and 10 (vertical echo, closing unit) shared by every hand?

Written before any per-hand item value. The gate phase plants and shuffles only. The `score` phase runs after the gate result is
appended below and `ORDER.md` records the file hashes (nothing is committed from this sprite; the coordinator commits).

## Hypothesis, favor, refutation

- Shared (the writing system): every hand with enough text shows the item.
- One hand's (a scribe's habit): exactly one testable hand shows it, the other testable hands do not.
- Strongest alternative to "not shared": a hand-level miss is low power, not absence. The echo's size is not pinned even in the pooled
  text ([.028, .088] over quires, F464) and hands 5 and A-1 hold under 900 words. So the gate decides what a miss may mean.
- Favors shared: at least two hands pass the gate and every one that passes is positive by the item's own threshold.
- Favors a habit: exactly one hand passes the gate and is positive while another passing hand is not.
- Refutes "shared": a hand that passes the gate and is not positive, with another testable hand positive (one hand's or mixed).
- Cannot decide: fewer than two hands pass the gate (untestable). The record then holds descriptive values only.

## Readings, hands

ZL3b-n primary, IT2a-n beside. Hand = the page's `$H` in ZL3b's headers (`t459_hands.page_info`), used for both readings, so IT2a's
line counts per hand equal T668's. f115r (`$H=@`) and pages without a hand are left out. Lines are T389's pooled line list
(`t328_gap_junction.lines`, the list item 6 and item 10 read), cut by page. Groups: hands 1, 2, 3, 5 and "A-1" (`$L=A`, hand not 1).
Hand 4 has no paragraph lines. T668's counts reproduce: 1,477 / 1,227 / 1,180 / 94 / 80 lines (ZL3b).

| Hand | Lines | Words | Words of 2+ glyphs | Pages | Layouts |
|---|---:|---:|---:|---:|---|
| 1 | 1,477 | 10,447 | 9,956 | 112 | A |
| 2 | 1,227 | 10,773 | 10,501 | 46 | B |
| 3 | 1,180 | 11,640 | 11,322 | 30 | A, B |
| 5 | 94 | 871 | 852 | 7 | B |
| A-1 | 80 | 747 | 728 | 2 | A |

## Items, statistics, thresholds (T389's panel, functions unchanged)

| Item | Core function | Statistic | Positive by the item's own threshold |
|---|---|---|---|
| 6 vertical echo | `t358_vertical_echo.measure(lines, Random(358))` through `t389_panel.item6` | peak = O/E(d=0) minus the mean O/E(d=+-2); z at d = 0, T357's null (page, fifth of line, parity class; 1,000 permutations) | peak >= .05 and z(d=0) >= 4 |
| 10 end lock | `t402_end_lock.windows(words, Random(402))` | mean P(final \| last glyph) over 200 windows of 150 words of 2+ glyphs | value >= .777, the pooled ZL minimum over A and B (T389's `V10`) |

Item 10 per hand: `windows` runs per layout the hand has (A, B) on that layout's words, `Random(402)` fresh each, and the hand's value is the
minimum, as T389 takes the lower of A and B. A layout needs at least 151 words of 2+ glyphs. The 0.777 comparison is a fixed number; it is
not recomputed per hand.

Reproduction before any hand: the pooled ZL3b values through this code must equal T389's logged ones: item 6 peak .053, z 7.1; item 10
.777. Run before this plan was written: peak .0529, z0 7.12, item 10 A .7768, B .8099, min .7768. They match. Stop and report if a rerun does not.

## Plants: what the item's history has

- Item 6. The original task (T358) planted nothing. Its controls were Bibles poured into the Voynich's lines and T331 generator text.
  The plant in the item's history that adds the first-glyph echo to text is T549's `plant_echo` (F656, T549 section 3): a lower word whose
  first glyph differs from the word above's is exchanged, with probability `frac`, with a later word of the same page that starts with
  that glyph (the word inventory is kept). This gate uses it, imported unchanged. It is not the original task's plant, since there was none.
  Under the strict reading of the rule (original task only) item 6 would be descriptive only. Both readings are reported.
- Item 10. No task planted an end lock in the Voynich's text. T402's sanity check rewrites Latin's final s as its own symbol and its positive
  control is Greek and Hebrew; neither is a plant in a hand's text. Item 10 is descriptive only, with no gate and no verdict.
  An exploratory reading of its per-hand values against .777 is labeled exploratory.

## Item 6 gate

Gate base: the hand's lines with words from the second on shuffled within (page, fifth of the line by word index), first words kept. This
removes vertical contact as T357's null does and keeps page vocabulary, line lengths and the position mix. A fresh base per run.

- Runs: 20 per hand and reading. Base seeds 692000 + i, plant seeds 693000 + i (half) and 694000 + i (full).
- Plant strength: `frac` of `plant_echo`, set per hand and reading by bisection on three calibration bases (seeds 691000-691002) so that the
  mean added peak equals the target. The peak used for calibration is the item's peak with the null's exact expectation in place of
  permutations (a calibration aid only; detection uses `measure` unchanged).
- Primary gate (the rule as written): target = half the pooled ZL peak, +.0265 (.5 x .0529).
- Detection: `measure` on each planted text; positive by the item's threshold (peak >= .05 and z0 >= 4). A hand passes with at least 16 of 20.
- False positives: the same threshold on the 20 unplanted bases; a hand that has more than 2 of 20 is also set aside.
- Exploratory gate E1 (not the rule; labeled so): target = the full pooled peak, +.0529. It is added because the rule's half-size plant
  cannot reach the item's own bar. A plant of +.0265 gives a peak near .027 plus noise, and the bar is .05. The primary gate is expected to
  fail every hand for that reason. It is run anyway and reported as the result. E1 shows whether a hand could show the full effect.
- Hands under 50 lines are not gated (untestable).

Per item verdict (rule as written): shared if every testable hand (at least two) is positive; one hand's if exactly one testable hand is
positive and the others are not; untestable if fewer than two hands pass the gate; else mixed. Item 6 with E1 passes would be named
"exploratory" in the report. Beside: IT2a for each hand; hand 1 against A-1 where testable.

## Descriptive columns (not part of the verdict)

Item 6: n pairs, O/E at d = 0, peak, z0 from the item's function; a page-bootstrap interval of the peak (1,000 draws, the exact-expectation
peak, not the permutation one). Item 10: window value per layout, hand minimum, window SD, page-bootstrap interval of the value (200 draws).

## Checks

- Fixture (`t692_gate.py ... fixture`): hand grouping equals T668's line counts; the base shuffle keeps each page's word multiset, line lengths
  and first words; the plant keeps each page's word multiset and first words; the calibrated plant reaches its target within .004 of peak on the
  pooled ZL text; the unplanted base has peak and z0 near zero. A mutated plant (`--mutate=plant`, frac 0) must fail the fixture.
- Reproduction of the pooled values, as above, in the score phase before any hand.

## Order

1. This file. 2. Fixture. 3. Gate (all parts). 4. Gate table appended below, hashes in `ORDER.md`. 5. Score. 6. Report.

## Gate result (appended before any observed per-hand value)

Fixture passed; its `--mutate=plant` run failed as required (fixture.log, fixture_mutate_plant.log). 20 runs per hand, reading and kind. "Half" is the rule's plant (+.0265), "full" is exploratory E1 (+.0529). Detected = peak >= .05 and z0 >= 4 by `measure`. Added peak is the calibration's exact-expectation peak on three bases.

| Reading | Hand | Lines | Plant frac half / full | Added peak half / full | Detected half of 20 | Detected full of 20 (E1) | False of 20 | Gate (rule) | Gate E1 |
|---|---|---:|---|---|---:|---:|---:|---|---|
| ZL3b | 1 | 1477 | 0.011 / 0.024 | +0.0270 / +0.0512 | 0 | 3 | 0 | untestable | untestable |
| ZL3b | 2 | 1227 | 0.007 / 0.015 | +0.0271 / +0.0518 | 1 | 2 | 0 | untestable | untestable |
| ZL3b | 3 | 1180 | 0.007 / 0.017 | +0.0252 / +0.0528 | 0 | 4 | 0 | untestable | untestable |
| ZL3b | 5 | 94 | 0.004 / 0.012 | +0.0326 / +0.0467 | 0 | 0 | 0 | untestable | untestable |
| ZL3b | A-1 | 80 | 0.008 / 0.010 | +0.0291 / +0.0497 | 0 | 0 | 0 | untestable | untestable |
| IT2a | 1 | 1477 | 0.007 / 0.016 | +0.0260 / +0.0530 | 0 | 0 | 0 | untestable | untestable |
| IT2a | 2 | 1228 | 0.009 / 0.016 | +0.0261 / +0.0531 | 0 | 1 | 0 | untestable | untestable |
| IT2a | 3 | 1179 | 0.007 / 0.013 | +0.0269 / +0.0525 | 0 | 2 | 0 | untestable | untestable |
| IT2a | 5 | 94 | 0.004 / 0.008 | +0.0341 / +0.0487 | 0 | 0 | 0 | untestable | untestable |
| IT2a | A-1 | 80 | 0.006 / 0.008 | +0.0157 / +0.0548 | 0 | 0 | 0 | untestable | untestable |

Mean peak / z0 of the 20 runs (unplanted, half, full):
- ZL3b_1: peak +0.007 / +0.045 / +0.083; z0 -0.2 / 1.2 / 2.6
- ZL3b_2: peak -0.011 / +0.023 / +0.052; z0 -0.4 / 1.0 / 2.3
- ZL3b_3: peak -0.011 / +0.018 / +0.066; z0 -0.4 / 0.8 / 2.8
- ZL3b_5: peak +0.021 / +0.040 / +0.071; z0 0.0 / 0.2 / 0.5
- ZL3b_A-1: peak -0.020 / +0.019 / +0.017; z0 -0.0 / 0.5 / 0.4
- IT2a_1: peak +0.004 / +0.028 / +0.056; z0 0.1 / 0.8 / 1.9
- IT2a_2: peak -0.009 / +0.023 / +0.058; z0 -0.2 / 1.2 / 2.8
- IT2a_3: peak -0.004 / +0.024 / +0.057; z0 0.1 / 1.2 / 2.6
- IT2a_5: peak +0.020 / +0.053 / +0.069; z0 0.1 / 0.4 / 0.5
- IT2a_A-1: peak -0.006 / +0.032 / +0.031; z0 0.3 / 0.7 / 0.7

Result: no hand passes the rule's gate in either reading (best: 1 of 20). No hand passes E1 either (best: 4 of 20, ZL3b hand 3). The pooled z0 of 7.1 comes from 20,000 pairs; a hand has a third of that, and the planted full effect gives z0 of about 2 to 3. False positives: 0 of 20 everywhere. Item 6 is therefore untestable under the rule as written, and under E1. Item 10 has no plant in its history: descriptive only, no gate.
