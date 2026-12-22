# T940: does a slot-class null account for B's low repeat share? (#543)

**Answer: refuted; slot classes account for most of it.** Holding each glyph's slot class fixed (5 position bins) moves B's D from -.134 / -.137 (T936, plain shuffle) to -.052 (IT2a-B) and -.054 (ZL3b-B), so 61% of the deficit goes. Both fall inside the Bible range (min -.061 / -.064, q05 -.055 / -.056), but at its lower edge: 4 of 57 Bible stretches are as low or lower. All B gates and Bible controls passed, the `python -I` rerun was byte-identical, and the plan hash matched at scoring.

Plan and rule: `plan.md` (hash in `plan.sha256`, committed before the gate run). Script: `scripts/t940_slot.py`. Graph: `t940.svg` from `scripts/t940_graph.py`.

## Result

| Cell | Words | Types 4+ | R | null mean | D_slot | p_low | Bible min / q05 / q95 / max | Call | T936 plain D |
|---|---|---|---|---|---|---|---|---|---|
| IT2a-B | 22,797 | 4,470 | .392 | .444 | -.052 | .001 | -.061 / -.055 / +.027 / +.048 | natural-like | -.134 |
| ZL3b-B | 23,002 | 4,402 | .397 | .451 | -.054 | .001 | -.064 / -.056 / +.026 / +.048 | natural-like | -.137 |
| IT2a-A | 11,081 | 2,926 | .444 | .448 | -.004 | .316 | -.080 / -.054 / +.040 / +.058 | natural-like (info) | -.063 |
| ZL3b-A | 11,194 | 2,887 | .437 | .441 | -.004 | .248 | -.079 / -.051 / +.037 / +.059 | natural-like (info) | -.068 |

The verdict rule: B natural-like in both readings, so REFUTED. The B D_slot sits 0.003 to 0.004 above the Bible q05, and p_low stays at the floor (.001), so the null itself still counts it low; the Bible range is what makes it natural-like. A's D_slot is at the shuffle value (-.004). Token-weighted D_slot (report only): -.101 and -.100 (B), -.042 (A).

## Acceptance

| Check | Bar | Result |
|---|---|---|
| Shuffled lexicon called outside natural (B) | <= 10 of 1,000 | 0, 0 |
| Below plant (D -.12) called below natural (B) | >= 900 | 1,000, 1,000 |
| Same plant called natural-like (B) | <= 100 | 0, 0 |
| Above plant (D +.11) called above natural (B) | >= 900 | 1,000, 1,000 |
| Same plant called natural-like (B) | <= 100 | 0, 0 |
| Bible reference stretches outside natural / natural-like (B, of 57) | <= 9 / >= 44 | 4 / 50, 4 / 50 |
| Bible held-out stretches outside natural / natural-like (B, of 38) | <= 6 / >= 29 | 2 / 32, 3 / 32 |
| `python -I` rerun of gate and control files | identical | 8 of 8 |
| A cells (info only) | same bars | all pass |

Plants calibrated to D_slot -.1200 / -.1203 and +.1111 / +.1090 (B). Slot-shuffled D has mean +.001 to +.002 and sd .0056. The below plant's reach shows the cell's slot-null mean is at least .12.

## Beside (no verdict), at ZL3b-B's size

| Text | D_slot | D plain (T936) | D under T395's three layers |
|---|---|---|---|
| ZL3b-B (manuscript) | -.054 | -.139 | -.071 |
| Timm, 20 texts | -.049 to +.038 | -.033 to +.021 | +.002 to +.047 |
| Naibbe | -.073 | -.171 | -.087 |
| Dante verse | -.009 | -.018 | -.024 |

Timm reads natural-like in 19 of 20 (timm-05 undecided, +.038) and Naibbe reads below natural (-.073, under the Bible minimum -.064). Under T395's three-layer null (core, mantle, crust) the manuscript keeps -.071, below every Timm text (+.002 to +.047), so the layers account for less of B's deficit than the five position bins do and less than they do for Timm. This row has no natural range and is exploratory. Token-weighted D_slot: Timm -.135 to +.024, Naibbe -.095, manuscript -.100.

## What ran

| Step | Exit |
|---|---|
| natref (Bible only), dry (200 copies, plants and Bible only), controls pilot | 0 |
| gates x 4, controls x 4 (committed b9404b6b before any manuscript D) | 0 |
| `-I` rerun of gates and controls (2 at a time), det | 0 |
| score, beside, graph | 0 |

## Deviations

* Plant targets (B -.12 / +.11, A -.14 / +.12) are the Bible-only minimum - .06 and maximum + .06, rounded, set from the Bible-only reference before any manuscript D. The bars are T936's and were not changed after the pilot.
* The author had read T936's B result (R .39 to .40, D -.13) before the plan, so the direction is not blind. The five bins, equal-count cuts and bars were set from Bible-only and plants-only runs.
* The below plant reaching -.12 shows the null mean on the cell's lexicon is at least .12; this is a null-only number, seen at the dry run and gate steps, not a manuscript R.
* The Bible's false-outside rate is about 7% per cell; a call of "below natural" would have carried that base rate.
* Gates and controls ran four processes at a time; the `-I` determinism rerun ran two at a time.
* The beside step also computes the manuscript cell's D_slot (a second null seed, -.0541 against the scored -.0539); the scored value is `scores.csv`.
* Not run: other bin counts (K), hands (the parse has no hand labels), other length cutoffs. Pilot files were scratch.

## Caveats

The slot classes come from each text's own glyph positions, so the null is stronger for texts with sharp positions, and the Bible range is built the same way. Five position bins are a data-derived order, not Stolfi's layers. The call sits at the Bible's lower edge, so a different bin count could move it; that was not run. The test shows that a fixed slot order takes up most of the deficit, not that the remaining -.05 is noise: 4 of 57 Bible stretches reach it.
