# T718 plan: items 1 and 3 by hand, with a plant and a bar scaled to it

Written before any gate run and before any observed per-hand value of either item. Before this file I ran only: the pooled
timing and shape check of the two item functions on shuffled and planted pooled text (`scripts/t718_explore.py`, single draws, no
hand cut). It showed that the T219 gain on an unplanted base is noisy (sd about .5 at pooled size) and that the item 3 z responds
slowly to the plant. Both facts are used below.

## Question

T689 could not gate item 1 (a word has three parts) and item 3 (the first glyph is chosen first) by hand, because neither had a
plant. T692 showed that a half plant read against the pooled bar cannot pass by design. This task gives each item a plant and reads
a hand against a bar at the plant's own scale. Can each hand be tested, and is hand 2's low item 1 gain (+.18 ZL) different from chance?

Mechanism, in a scribe's terms. The pen leaves the last glyph of one word and starts the next. Item 3 plant: with chance q the
scribe picks the first glyph of a word from the table of what follows the last glyph before it. Item 1 plant: with chance q the
scribe writes the middle of a word (what is left after the first and last glyph, T219's split) from the table of what follows the
middle of the word before it.

## Alternatives and what decides

- Shared: every testable hand shows the item above its scaled bar.
- One hand's habit: exactly one testable hand shows it.
- Favors the hypothesis that each hand can be tested: at least two hands pass the gate for the item, for both items.
- Refutes it: fewer than two hands pass the gate for an item. The item is then untestable by hand under this rule, and no call is made.
- The test cannot deliver a call on an item whose half plant is not detected in 16 of 20 bases; the gate exists to say so.

## Data, hands, cells (T689's, unchanged)

ZL3b-n primary, IT2a-n beside, both through `t689_hands.base` (T414 loader swap). Hand = page's `$H` header in the reading read;
f115r and pages without a hand are left out of every hand. Cells by Currier language: 1/A, 2/B, 3/B are scored; 5/B and 3/A are
below the 4,000-pair floor and are descriptive only (value and own-scale bar printed, no gate, no call). Hand 4 has no cell.
Page counts must equal T689's (ZL3b 112, 46, 28, 7, 2). Item 1 reads `scorecard.structure` layouts, item 3 reads the `t325.build`
paragraphs, as in T689; the cut keeps pages of the cell.

## Values (one per item per cell)

| Item | Value | Function (T389's, unchanged) |
|---|---|---|
| 1 | T219 gain: both-off ratio minus first-off ratio | `t219_core.ratios(S)` (seed 2, 4,000 pairs, 10 draws) |
| 3 | z of end to first glyph given the rest | `t335_left_to_right.sep(paras, 3)`, key `end -> F given rest` |

The T225 grid (item 1) and the reverse z (item 3) are computed for the observed cells and printed beside. They are not in the call.
The call uses one value per item, since the scaled bar is one number.

## Base, bar, plant, gate

- **Base**: the cell's words shuffled within each page over all non-first positions of its lines; first words of lines, line lengths
  and layout kept. 20 bases per cell and item, seeds 718000+i. (Items 1 and 3 use their own layouts, so each shuffles its own.)
- **Scaled bar**: the 95th percentile (numpy linear, on the 20 base values) of the cell's own unplanted bases. A value is present if it
  is greater than the bar. One-sided.
- **Plant bases**: 20 further bases, seeds 718500+i, planted with seeds 718900+i. The planted values are read against the bar.
- **Gate**: a cell whose half plant is present in fewer than 16 of the 20 planted bases is untestable for that item.
- **Item 3 plant**: in every line, each word after the first with 2 or more glyphs takes, with chance q, a new first glyph drawn from
  the table first glyph given last glyph of the word before it. The table counts in-line adjacent pairs of the pooled text of the
  cell's language, all pages of that language in the reading (A for hand 1, B for hands 2 and 3), second word of 2 or more glyphs.
  A context seen fewer than 2 times draws from the language's marginal first-glyph counts. The previous word's last glyph is never
  changed by this plant.
- **Item 1 plant**: in every line, each word after the first with 3 or more glyphs takes, with chance q, a core drawn from the table core
  given the core of the word before it, as written (so a planted core feeds the next draw). Core = word minus first and last glyph
  (T219's `both off` split). A word under 3 glyphs has the context "none". Table from the pooled text of the cell's language, in-line
  pairs whose second word has 3 or more glyphs. Contexts seen fewer than 2 times draw from the marginal core counts. First and last
  glyph are kept.
- The cell hand uses its language's q. Plants are never calibrated per hand.

## Calibration on the pooled text first (per reading, item, language)

Target = halfway between the base and the logged pooled ZL value: (mean of the unplanted pooled bases + logged) / 2. Logged values:
ZL3b gain A .8483, B .5412 (T389); z A 6.044, B 11.787. IT2a gain A .65, B .43; z A 5.76, B 11.12 (T414, to the digits logged).
q is found by bisection on [0, 1] (4 steps, then linear interpolation inside the final bracket), on paired pooled bases and plants
(item 1: 30 draws; item 3: 8 draws, seeds 7181xx and 7183xx). It is then checked on fresh paired draws (item 1: 100; item 3: 24;
seeds 7182xx, 7192xx...): the mean planted value must lie within 10% of the target, |mean − target| <= .10 |target|, where the
target uses the mean of the same fresh bases. If the check fails, q is moved by a secant step through the check means and checked
again on new seeds, at most 3 checks. If none passes, stop and report: the item has no calibrated plant and no gate is run for it.
The fresh unplanted pooled bases and plants also give the pooled-scale detection used in the expected-detection section.

## Calls (the rule)

Per item, over the testable hands (cells that pass the gate; 1/A, 2/B, 3/B only):

| Condition | Call |
|---|---|
| Fewer than two testable hands | untestable |
| Every testable hand present | shared |
| Exactly one testable hand present | one hand's |
| Otherwise | mixed |

Beside each call: the item's own pooled-bar value T689 reported for the cell (read from `results/t689/score_*.json`) and the same
procedure on IT2a. Task verdict: favored if both items have two or more testable hands; untestable if neither has; undecided if
exactly one has. Calls are reported per item whatever the verdict. Hand 2's item 1 gain reads as different from chance only if
hand 2 passes the item 1 gate and its gain is above its scaled bar; if it passes the gate and the gain is below the bar, it is
indistinguishable from an unplanted shuffle at its own scale; if it fails the gate, nothing can be said.

## Reproduction

- Before the calibration: pooled values through the T689 code (`t689_hands.py repro`, run unchanged) equal the logged ones, ZL3b to 1e-9 and IT2a to the digits logged (`repro_ZL3b.json`, `repro_IT2a.json` here).
- After the gate and before any call: each cell's value through the T689 code is compared with `results/t689/score_*.json`
  (gain, best cell, both z). A difference stops the task. The per-hand run waits until after the gate so that no per-hand
  value exists before the gate is fixed.

## Exploratory (labeled exploratory in the report; declared before scoring)

1. Hand 2 without quire M: both values read against hand 2's scaled bar and against 20 bases of the trimmed text (same procedure, no plant).
2. Quire M against 20 size-matched draws of hand 3's B pages (random page sets at M's word count, `Random(718)`): M's value and its rank among the draws.
3. Descriptive cells 5/B and 3/A with their own 20-base bars.

## Expected detection with this bar (to be filled in from the calibration, before the gate)

For each cell the addendum gives the expected detection of the half plant: at pooled scale, the share of fresh planted pooled
texts above the 95th percentile of the fresh unplanted pooled texts; for item 3 scaled to the cell by z proportional to the
square root of its adjacent pairs, planted mean z * sqrt(n_cell / n_pooled) against the base bar; for item 1 the pooled share without
a size scale (a cell has fewer pairs than pooled B, so this is an upper bound for hands 2 and 3). The probability of passing the gate
is the binomial chance of 16 or more present in 20 at that share. The design can pass for a cell if this chance is at least .5. If it
is below .5 the gate is still run, since it is the rule, and the cell is predicted untestable.

## Order of work and files

1. `t718_explore.py` single-draw check (done), `repro_ZL3b.json`.
2. This file, frozen by `plan.sha256`.
3. `t718_calib.py`: calibration and check per reading, item, language; `calib_*.json`.
4. Addendum to this file: calibrated q and expected detection; plan.sha256 updated, earlier hash kept in `ORDER.md`.
5. `t718_gate.py`: bases and planted bases per hand; `gate_*.jsonl`, `gate.json`. The score phase refuses to run without the gate.
6. `t718_score.py`: observed cells, reproduction against T689, calls, exploratory; `score_*.json`; `t718_report.py` and `t718_graph.py`.
7. `REPORT.md` in `~/out321`.

Nothing is committed or pushed from this sprite.

## Addendum 1 (ZL3b calibration, written before any gate run)

Calibration protocol as above, run unchanged (`t718_calib.py`, `calib_ZL3b_*.json`).

| Item | Language | Logged | q | Checks | Planted / halfway at the last check | Within 10% |
|---|---|---:|---:|---:|---:|---|
| 3 | A | 6.044 | 0.516 | 2 | 3.106 / 3.075 = 1.01 | yes |
| 3 | B | 11.787 | 0.261 | 1 | 5.811 / 5.925 = 0.98 | yes |
| 1 | A | .848 | 0.005 (floor) | 3 | 1.190 / 1.007 = 1.18 | **no** |
| 1 | B | .541 | 0.040 | 3 | 0.350 / 0.243 = 1.44 | **no** |

Item 1 has no calibrated plant in either language, so by the rule it is stopped and reported: no half plant is read for it, no gate is
run, and its call is untestable. Why, from the calibration data. The T219 gain of an unplanted base is heavy tailed because the
denominator, the whole-word MI excess of a shuffled text, is near zero (about .01). In pooled A the 100 fresh bases have mean 1.1 to 1.4,
median .9 and sd 1.7, above the logged .85, so a plant that halves the distance to the logged value does not exist (q is at the floor).
In pooled B the base sd is .6 and the plant response is steep (mean 1.2 at q = .125, 4.4 at .25), so the mean of 100 draws moves by more
than the 10% band (the band is about .024; the standard error of a 100-draw mean is about .06).
The gate script still reads the 20 unplanted bases of every item-1 cell, to give the scaled bar, but plants nothing and sets the gate false.
Exploratory, labeled as such, not a gate: item 1 in B at q = .040, the last check's q, planted into hands 2 and 3 (`gate_*_x_1.json`).

Expected detection with the scaled bar, ZL3b (`t718_expected.py`, `expected.md`): item 3, from the passing check's pooled bases and plants
(24 each):

| Item | Cell | q | Pooled share above bar | Cell share (z scaled by sqrt of pairs) | Chance of 16 of 20 | Design can pass |
|---|---|---:|---:|---:|---:|---|
| 3 | 1/A | 0.516 | 0.96 | 0.93 | 0.99 | yes |
| 3 | 2/B | 0.261 | 1.00 | 0.99 | 1.00 | yes |
| 3 | 3/B | 0.261 | 1.00 | 0.99 | 1.00 | yes |

Item 3 is expected to pass the gate in all three hands. Item 1 has no plant, so no expected detection. IT2a calibrations finish after
this addendum; their q and expected detection go in Addendum 2, before the IT2a gates. The ZL3b gates run after this addendum.

## Addendum 2 (IT2a calibration, written on dh170 before any IT2a gate run)

Continued on dh170 after the sprite stopped. Check before this addendum: plan.sha256 matched plan.md (addendum 1), and the ZL3b gate cell
3/B item 3 rerun from `calib_ZL3b_3_B.json` with `t718_gate.py` gave a byte-identical `gate_ZL3b_3_3.json` (bar 1.207, 17 of 20 detected).
IT2a calibration, same protocol, run unchanged (`calib_IT2a_*.json`):

| Item | Language | Logged | q | Checks | Result |
|---|---|---:|---:|---:|---|
| 3 | A | 5.76 | 0.518 | 1 | passed |
| 3 | B | 11.12 | 0.257 | 1 | passed |
| 1 | A | .65 | 0.198 | 3 | **no calibrated plant** |
| 1 | B | .43 | 0.042 | 1 | passed (plant 0.161 against target 0.165) |

Item 1 in IT2a A is stopped as in ZL3b: no half plant, no gate, untestable for hand 1. Item 1 in IT2a B has a plant, so hands 2 and 3 are
gated for it.

Expected detection with the scaled bar, IT2a (`t718_expected.py`, `expected.md`):

| Item | Cell | q | Pooled share above bar | Cell share | Chance of 16 of 20 | Design can pass |
|---|---|---:|---:|---:|---:|---|
| 3 | 1/A | 0.518 | 0.88 | 0.84 | 0.78 | yes |
| 3 | 2/B | 0.257 | 1.00 | 0.98 | 1.00 | yes |
| 3 | 3/B | 0.257 | 1.00 | 0.98 | 1.00 | yes |
| 1 | 2/B | 0.042 | 0.22 | 0.22 | 0.00 | no |
| 1 | 3/B | 0.042 | 0.22 | 0.22 | 0.00 | no |

IT2a item 1 in hands 2 and 3 is predicted untestable. The gate runs for it anyway, since it is the rule. The IT2a gates run after this addendum.
The ZL3b gates (sprite, after addendum 1) are unchanged.
