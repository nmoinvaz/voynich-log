# T451: labels as abbreviated plant and star names

**Verdict: control-failed.** Control C1 failed for star names, so by the fixed rule the Voynich labels were not scored. The hypothesis is neither favored nor refuted.

## Tested

Whether abbreviated Latin plant names and star names match Voynich plant (`Lp`, `Lf`) and star (`Ls`) labels on word-length CV and end lock, while plain names do not, with Timm's generator words of the same length distribution as the alternative. Plan and rule: `results/t451/plan.md` (written before any scoring).

## Data

| Set | Source | Size |
|---|---|---|
| Plant names | Macer Floridus and Hortulus headings (Latin Wikisource) | 90 names, 2 with two words |
| Star names | IAU-CSN, `HR` stars approved by 2017-09-05 | 285 names, all one word |

`dl/dioscorides` is Greek with no headings and `dl/stars` is a CDS 404 page, so neither was usable (see `sources.md`).

## Rule (fixed)

Target = Voynich label value in the same transcription (ZL, IT2a). Band = max(25% of target, .03), as T448. MF at equal small n. Favored: in all 4 cells (plants and stars, ZL and IT2a) heavy abbreviation matches CV and MF, plain does not match both, and heavy MF is as close to the target as Timm's. Refuted: nothing moves into the band. Control-failed if any of C1 to C5 fails.

## Controls

| ID | Control | Result | Pass |
|---|---|---|---|
| C1 plants | Heavy abbreviation shortens names >= 20% | -25.9% (7.47 to 5.53 signs) | yes |
| C1 stars | same | **-17.3%** (6.68 to 5.53 signs) | **no** |
| C2 | Small-n MF separates Voynich A text from plain Latin (>= .25) | .778 vs .351, +.428 | yes |
| C3 | Bible heavy minus plain MF >= .03 at n = 60 | +.120 | yes |
| C4 plants | Planted final `y` raises MF >= .10 | .437 to .939 | yes |
| C4 stars | same | .192 to .947 | yes |
| C5 | Parser reproduces T390's Ls counts (74 ZL, 76 IT2a) | 74 and 76 | yes |

Light abbreviation shortens plants by 6.0% and stars by 1.8% (descriptive).

## Why C1 failed

T448's heavy rules cut mainly long words: affixes (-us, -rum, con-), nasal strokes, and contraction above 6 signs. Star names are short (6.7 letters) and Arabic in form, so few rules apply. The instrument is not broken: C2 to C4 and C5 pass. The failure says T448's rules cannot shorten these star names by the required 20%, so the star half of the test cannot be run as written.

## Results table

No Voynich scores. By the rule the cells are empty.

| Cell | Moved into band | Heavy vs Timm | Verdict |
|---|---|---|---|
| plants ZL, IT2a | not scored | not scored | - |
| stars ZL, IT2a | not scored | not scored | - |

## Limits found before scoring

* Two-word names are almost absent from both sources (2 of 90 plants, 0 of 285 stars). Voynich labels have about 14% two-word forms (T435). The two-word share and small-set second-word measures can only fail for these sources. A source with names like "Cor Leonis" or "Oculus Tauri" is needed to test that part.
* The IAU spellings are modern. They are not the forms engraved on 14th-century astrolabes (T390's retes are not in this checkout).
* 90 plant names give a noisy MF; the plan marks a cell noisy when the Voynich target's bootstrap interval exceeds the band, and noisy cells cannot count toward favored.

## Files

* `~/w67/scripts/t451_label_names.py` (controls, then scoring; scoring code is untested because it never ran)
* `~/w67/results/t451/`: `plan.md`, `controls.md`, `t451.md`, `run.log`, `sources.md`
* `~/w67/dl/t451_plants/` (macer.json, hortulus.json), `~/w67/dl/t451_stars/IAU-CSN.txt`
* `~/out67/REPORT.md`

Run: `cd ~/v/vr && nice -n 10 python3 -I -B -u ~/w67/scripts/t451_label_names.py . ~/w67/dl/bible ~/w67/scripts ~/w67/dl ~/w67/results/t451` (under a minute).

## Open leads (coordinator's call)

1. Plants alone pass every control. A plants-only run needs a plan change, since the plan's rule fails the whole test on any control. I did not make that change or score anything.
2. For stars, a source of medieval Latin or astrolabe forms (alhabor, aldebaran, "cor leonis") is closer to what a scribe would write and longer, so C1 may pass. T390's astrolabe rete pages are the obvious source.
3. A room-fitted truncation (cut each name to the label's available space, as T435 suggests) matches the hypothesis better than T448's fixed rules. It would be exploratory and needs its own plan.
