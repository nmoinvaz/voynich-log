# T719 plan: does every hand avoid repeating the glyph across the space? Item 2's two halves by hand

Written before any gate run and before any T719 per-hand value. Sections "Calibration" and "Expected detection" are appended after the pooled calibration and before the gate (marked below). Nothing is committed from this sprite; the coordinator commits.

## Question

T690 found item 2's junction MI half (the last glyph of a word predicts the first glyph of the next) in hands 1, 2 and 3 (MI z 32-72), but could not gate the same-glyph half (the next word's first glyph avoids repeating the previous word's last glyph): its plant was found in 0-3 of 20 at the item's fixed bar (same-glyph z <= -4). The avoidance also looks weakest in hand 3 (same O/E .83 in ZL3b, .94 in IT2a, against .72-.74 in hands 1 and 2). A fixed bar of -4 is out of reach of a half-strength plant in a 10,000-word hand, so the gate said nothing. This task scales the bar to the plant and gates each half on its own plant.

Favors "shared by every hand": every testable hand has the half present. Favors "one hand's habit": exactly one testable hand has it. Refutes "shared": a testable hand without it. The evidence cannot answer for a half when fewer than two hands pass its gate: untestable.

Mechanism framing: a scribe's habit of choosing how to begin a word after finishing the previous one (a 15th-century hand-and-eye process), not a reading of the text.

## Rule (fixed before running)

- Manuscript statistics only. ZL3b-n primary (ZL decides), IT2a-n beside. No decoding.
- Hands and cells exactly as T690 (`t690_hands.py`: loaders, `$H` per page, pages without a hand such as f115r left out, cells by Currier language): 1 (A), 2 (B), 3 (B), 5 (B), A-1 (A pages of a hand other than 1, two hand 3 pages). Hands 1, 2, 3 decide. Hand 5 and A-1 are descriptive (T690's plan let hand 5 decide; this task does not).
- Item 2 statistic and null: `t690_hands.item2_cell`, which calls `t325_oddity_screen.screen` with T327's pairings, "word i -> word i+1", features L -> F, seeds 7 (A) / 1007 (B) plus 13, 200 permutations (the function `t389_panel.item2` runs). MI half value = MI z. Same-glyph half value = same-glyph z. O/E is reported beside. Imported unchanged.
- Base: `t325_oddity_screen.negative` (words permuted among slots of the same paragraph, place in line and line class), 20 bases per hand and reading, seeds exactly as T690 (`690-{reading}-{cell}-{i}`). The unplanted values of those bases must equal T690's gate file (checked in the gate output).
- Plant 1 (MI half): each word after the first in a line has its first glyph redrawn with probability `mix` from the pooled first-given-last table (pooled over the cell's language, same reading). Gates the MI half.
- Plant 2 (same-glyph half): T327's margin avoidance moved to the junction: when a word's first glyph equals the previous word's last glyph it is replaced with probability `q` by another first glyph drawn from the pooled first-glyph mix. Gates the same-glyph half.
- Plant strength: half the pooled ZL effect, in the item's own z. `mix` and `q` are tuned on the pooled text of the language (A, B; separately for each reading) until the mean planted value over 20 pooled bases is within 10% of halfway between the mean of the unplanted pooled bases and the logged pooled value (ZL3b: T389's log; IT2a: T690's `repro.json`). Search on the first 10 bases, verify on all 20. If no strength reaches 10%, stop and report; nothing is scored.
- Scaled bar, per hand and reading and half: MI half present if the value is above the 95th percentile (linear interpolation) of the hand's 20 unplanted MI z values; same-glyph half present if the value is below the 5th percentile of the hand's 20 unplanted same-glyph z values (one-sided, at the plant's own scale; the same 20 bases carry the plants).
- Gate, per half: the half's plant counts as found in a base if its value passes the hand's scaled bar. A hand whose plant is found in fewer than 16 of 20 is untestable for that half.
- Item 2 in a hand: present if both halves are. Testable for item 2 if both halves pass their gates.
- Verdict per item (MI half, same-glyph half, item 2): shared if every testable hand (at least two) is present; one hand's if exactly one testable hand is present; untestable if fewer than two hands pass the gate; else mixed (labeled "none present" when so).
- Beside, not deciding: IT2a; the item's own pooled-bar call as T690 reported it (`results/t690/verdicts.json`: MI z >= 4 and same z <= -4); hands 5 and A-1; hand 3's same-glyph O/E minus hand 1's, hand 2's and hands 1 and 2 pooled (summed O over summed E), with a page-bootstrap interval (2,000 draws, pages of each hand resampled with replacement, 95% percentile interval). O/E in the bootstrap uses the exact null expectation of the screen's within-line, within-place-class permutation (no permutation noise), computed from the same pairing code; its observed value is shown next to the screen's O/E.

## Reproduction

- Pooled ZL3b item 2 through this code equals T389's log (A MI z 33.30, same z -6.79, O/E .734; B 102.24, -6.76, .800), equals `t389_panel.item2`, and IT2a pooled equals T690's `repro.json`. Result: `repro.json`, all three checks true (run before this plan was finished).
- T690's per-hand values: they sit in the repository and were visible when this plan was written. Their recomputation (`score`, field `equals_t690`) runs after the gate files and this plan are hashed in `order.txt`. What the order protects is every T719-specific quantity: the plant strengths, the scaled bars and the gates, none of which depends on a hand's real text. The unplanted bases are reproduced against T690's gate files at gate time.
- Any mismatch stops the task.

## Run

`t719_halves.py` modes `repro`, `calib`, `gate`, `score`, `boot`, `report`; `t719_graph.py` draws `t719.svg` (each hand's value against its scaled bar, gate passes marked). At most 4 processes under `nice -n 10`, each run under 20 minutes.

## Calibration (appended after the pooled calibration, before the gate)

Pooled text of each language, 20 bases per row (seeds `719-cal-...`), mean planted value. Within 10% of halfway required: all eight rows pass. Logs in `logs/calib-*.log`, rows in `calib_*.json`.

| Reading | Lang | Half, strength | Logged pooled z | Unplanted mean | Target (halfway) | Strength | Planted mean | Off target |
|---|---|---|---:|---:|---:|---:|---:|---:|
| ZL3b | A | MI half, mix | 33.30 | -0.37 | 16.47 | 0.5259 | 16.54 | +0.4% |
| ZL3b | A | same-glyph half, q | -6.79 | 0.19 | -3.30 | 0.2655 | -3.24 | +1.7% |
| ZL3b | B | MI half, mix | 102.24 | 0.18 | 51.21 | 0.5820 | 50.37 | -1.6% |
| ZL3b | B | same-glyph half, q | -6.76 | -0.37 | -3.56 | 0.1747 | -3.63 | -1.8% |
| IT2a | A | MI half, mix | 29.78 | -0.13 | 14.82 | 0.5332 | 14.27 | -3.7% |
| IT2a | A | same-glyph half, q | -5.31 | -0.27 | -2.79 | 0.2064 | -2.70 | +3.3% |
| IT2a | B | MI half, mix | 102.05 | -0.23 | 50.91 | 0.6096 | 51.47 | +1.1% |
| IT2a | B | same-glyph half, q | -4.38 | -0.10 | -2.24 | 0.1162 | -2.23 | +0.5% |

Reading the table: T690's strengths (mix .5; q = half the pooled O/E deficit: .133 in A, .100 in B) gave a pooled same-glyph z of only about -1.7 (A) and -2.3 (B), under half of the pooled z. The z-halfway rule needs q = .27 (A) and .17 (B) in ZL3b, which is about twice the O/E deficit's half. The plant is therefore stronger in O/E terms than "half the deficit"; the rule's own definition (halfway in the item's z) is kept.

## Expected detection with the scaled bar (appended before the gate)

From T690's gate files (shuffled text only; the same 20 bases and seeds as this task's bases, so the bars are the bars the gate will use): each base's planted value is its unplanted value plus T690's paired plant shift scaled to the calibrated strength (`t719_expect.py`, `expect.md`). Plants found, of 20:

| Reading | Hand | MI bar | Expected MI plant found /20 | Same bar | Expected same plant found /20 |
|---|---|---:|---:|---:|---:|
| ZL3b | 1 | 1.85 | 20 | -0.92 | 20 |
| ZL3b | 2 | 1.29 | 20 | -0.94 | 16 |
| ZL3b | 3 | 2.21 | 20 | -1.67 | 16 |
| ZL3b | 5 | 1.38 | 20 | -1.64 | 5 |
| ZL3b | A-1 | 0.84 | 18 | -2.06 | 4 |
| IT2a | 1 | 1.54 | 20 | -1.25 | 17 |
| IT2a | 2 | 1.09 | 20 | -1.31 | 9 |
| IT2a | 3 | 0.88 | 20 | -1.08 | 14 |
| IT2a | 5 | 1.41 | 20 | -1.27 | 7 |
| IT2a | A-1 | 2.17 | 9 | -2.05 | 2 |

The check: with this bar the design can pass in ZL3b for hands 1, 2 and 3 on both halves, but the same-glyph half is at the edge in hands 2 and 3 (16 expected against a gate of 16), and fails in hand 5 and A-1 (descriptive only). IT2a's same-glyph half is expected to fail the gate in hands 2 and 3 (9 and 14), so IT2a's same-glyph and item 2 verdicts will probably read untestable. The MI half passes in every deciding hand of both readings. A ZL3b same-glyph verdict of "untestable" is a possible outcome, not a defect of the run, and is reported as such. Nothing is changed after seeing the gate.
