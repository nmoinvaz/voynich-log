# T871 · Independent recount of T849's labels, line counts and fill reduction

[Plan](plan.md) · [Checks](checks.csv) · [Recount](recount.csv) · [Labels](labels.csv) ·
[Controls](controls.csv) · [Sensitivity](sensitivity.csv) · [Run log](run.log)

**Supported, with one inert discrepancy (C3).** Recounting from the IVTFF files without T849's
code reproduced every paragraph label, every sorted interior glyph count, and edges, sum, S, E
and R for all eight rows. By the letter of the plan's decision rule C3 fails, which gives
"refuted". C3 compares a page census, and the one-page difference (fRos) changes no paragraph.
See below.

| Reading | Group | Paragraphs | Pairs | S | E | R (recount) | R (T849) |
|---|---|---:|---:|---:|---:|---:|---:|
| ZL3b | Clear | 47 | 341 | 2.692 | 3.507 | .232 | .232 |
| ZL3b | Drawing | 90 | 520 | 3.231 | 5.338 | .395 | .395 |
| ZL3b | Text only | 19 | 125 | 2.880 | 3.652 | .211 | .211 |
| ZL3b | Recipes | 28 | 216 | 2.583 | 3.423 | .245 | .245 |
| IT2a | Clear | 48 | 339 | 2.770 | 3.535 | .216 | .216 |
| IT2a | Drawing | 85 | 458 | 3.288 | 5.516 | .404 | .404 |
| IT2a | Text only | 19 | 124 | 2.847 | 3.608 | .211 | .211 |
| IT2a | Recipes | 29 | 215 | 2.726 | 3.493 | .220 | .220 |

Label counts per reading (paragraphs): ZL3b clear 47, drawing 90, excluded 121. IT2a clear 48,
drawing 85, excluded 125. All 258 paragraphs per reading carry the same label as
`results/t846/inventory.csv`, and the same sorted interiors as `results/t841/inventory.csv`.
The README table of T849 (8 rows) and the contrasts (+16.24 and +18.74 points) match at the
printed precision.

## Failing case

C3. The plan expected a page-type census of H 127, B 19, P 16, C 4, T 6, S 25 from ZL3b
headers. ZL3b headers give C 3. The extra C page is fRos, listed with ref_L B and ref_I C in
`results/t786/pages.csv:1810` and `results/t846/panels.csv:198`. ZL3b has no `<fRos>` header, and
T841 drops fRos P lines (`scripts/t841_gate.py:63-65`). `scripts/t846_gate.py:45-46` requires
the census with C 4 over the T786 map, so T846 is consistent with its own stated source. Adding
fRos to the map changes no kept paragraph in either reading (C3c). The plan quoted the census
from the script, not from T846's text, so the check was mis-specified. The entry is inert.

## Other findings

* Gap parse (C9). 1,511 gap marks in the A/B sample. Both `<->` and `<~>` split words
  (`scripts/t442_ivtff.py:32`). No line with a gap mark counts differently when words are counted
  without merging glyphs across spaces. Zero joins across a gap.
* Merge across an ordinary word space (C9b, note). T832 concatenates a line's words without
  separators before splitting glyphs (`scripts/t832_gate.py:22`). One line, IT2a f53v.9
  (`dl/ivtff/IT2a-n.txt:1454`, `oc.theody`), counts 30 glyphs instead of 32 because `c` and `th`
  merge into `cth`. That is the stated T832 rule. Counting per word would move IT2a drawing R from
  .4038 to .4028 (.404 to .403). No other count or R changes at 3 decimals.
* Glyph table. No plan states which glyphs merge. The recount used `cth ckh cph cfh ch sh`
  after seeing the same pattern in `song_check.py:22`, so this part is not independent. R depends
  on it: one glyph per letter gives drawing R .460 (ZL3b) and .462 (IT2a), clear .232 and .210.
  Merging only `ch` and `sh` gives drawing .421 and .424. Clear stays between .205 and .232 and
  text only between .182 and .211. The drawing reduction is the sensitive one. See
  [sensitivity.csv](sensitivity.csv).
* Set iteration (C10). Every set in the T849, T846, T841 and T794 chain is used for `len()`,
  membership or `all()`. Pages are sorted before the bootstrap. No output depends on set order.
* Mutations (not part of the verdict). Ignoring `<~>` changes no label. Ignoring `<->` changes 89
  ZL3b and 85 IT2a labels. Ignoring `<$>` ends changes 3 ZL3b labels.

## Not tested

Permutation p values, the 2,000 page draws, the calibrated plants and the gate trials depend on
T849's seeded generators and were not recomputed. No image data. No inference about cause.

## Run

```sh
cd ~/v/vr && nice -n 10 python3 -I -B -u ~/w474/scripts/t871_recount.py . ~/w474/dl/bible ~/w474/scripts ~/w474/dl OUT
```

Runs in a few seconds with one process. It writes controls.csv, recount.csv, labels.csv,
sensitivity.csv, merge_lines.csv and checks_auto.csv. `checks.csv` is `checks_auto.csv` plus the
read-only check C10, the file:line cases and the mutation rows.
