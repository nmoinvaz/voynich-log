# T1580 · Independent recount of T783's star and plant-ID comments

**Verdict: favored, with five unstated steps.** Every value T783 states reproduces exactly when I use its own conventions for those steps. Under my own reading, written from the plan alone, the headline claims hold (no class change in any edition, losses 5, 4, 4, 0, 0, 0 of the points units, no edition above 5%, all 14 plant pairs keep their notes) but the unit totals are off by 1 to 11 and the dot losses need one convention. The unstated steps are plan defects, not failing checks.

Plan: [plan.md](plan.md). Checks: [checks.csv](checks.csv). Counts: [counts.csv](counts.csv). Units: [units.csv](units.csv). Pairs: [pairs.csv](pairs.csv). Controls: [controls.csv](controls.csv).

Method: standard library only. Inputs read before counting were T783's README, the T781 and T782 reports and plans, the T781 to T783 task rows and F878. The counts below the default rule were saved before I read any script of the reviewed tasks (Amendment 5 in the plan). Two runs wrote byte-identical files. No Monte Carlo is involved.

## Controls

| Control | Expected | Observed |
|---|---:|---:|
| ZL3b against itself, points and dot units lost or changed | 0 | 0 |
| End-mark paragraph starts equal `<%>` starts on the analysis pages | 0 pages differ | 0 |
| 5 planted class flips counted as changed | 5 | 5 |
| 5 planted comment deletions counted as lost | 5 | 5 |

Two control runs failed first and are kept: [run 1](controls_run1_failed.csv) (the `<%>` control on all 227 pages, 64 differing, all outside quire T pages I analyze) and [run 2](controls_run2_failed.csv) (deletion control, 4 of 5, a second comment took over). Both were repaired in the control, not the matcher, and no edition was scored before they passed. See Amendments 1 and 2.

## Results against the stated values

Units lost or changed, by edition. "Mine" is my default rule with the f115r page included. "T783 reading" is the reviewed code's conventions re-implemented here.

| Quantity | Stated | Mine, as planned (`$H=3` pages) | Mine, default | T783 reading |
|---|---|---|---|---|
| Star starts in 3b | 233 | 222 | 234 | 233 |
| Points units (seven, eight) | 214 (128, 86) | 203 (126, 77) | 213 (127, 86) | 214 (128, 86) |
| Dot units, pages | 191, 16 | 180, 15 | 192, 16 | 191, 16 |
| Points lost, 1b 1c 1r 2b 3a 3b | 5 4 4 0 0 0 | 5 4 4 0 0 0 | 5 4 4 0 0 0 | 5 4 4 0 0 0 |
| Dot lost, same editions | 5 4 4 0 0 0 | 5 4 4 0 0 0 | 5 4 4 0 0 0 | 5 4 4 0 0 0 |
| Dot class changes, same editions | 0 | 4 3 3 0 0 0 | 4 3 3 0 0 0 | 0 |
| Largest share lost or changed | under 5% | 5.0% (9 of 180) | 4.7% | 2.3% |
| First match f107r.34 | 1c | 1c | 1c | 1c |
| First match f105r.11, f112r.42, f112v.45, f114v.8 | 2b | 2b | 2b | 2b |
| Scored plant pairs changed or lost, every edition | 0 of 14 | 0 | 0 | 0 |
| Pair notes identical to 3b's | not stated | 14 of 14 | 14 of 14 | |
| f27r-f42r has a literal Arum match | no | no, every edition | | |

The four dot class changes under my default are my artifact. In 1b, 1c and 1r a missing `<$>` merges two paragraphs, and my "last comment in the paragraph wins" then lets the second paragraph's comment replace the first's. With the first-line comment preferred (`pick_rank`) the changes vanish and the dot losses are 5, 4, 4, 0, 0, 0, with totals 215 and 192. All variants are in [counts.csv](counts.csv).

In all five lost points units in 1b, and in the units lost in 1c and 1r, the same class text sits on the comment line above the locus in the older edition. The unit is lost because the older file has no paragraph start there (no `<$>` at the end of the line before), not because the comment changed. I confirmed this by printing the lines above the five loci in the three files. T783 says "missing" and "assignment first matches"; that is correct, but "stable comments" is the stronger and true reading.

## Unstated steps

Each row is a step the plan or the reports leave open. The last column is what the reviewed code does and what I get under each choice.

| Step | What the reports say | Reviewed code | Effect on my numbers |
|---|---|---|---|
| Page set | "quire T text pages (hand 3, B)" | `$Q=T`, `$I=S`, minus f108v, f111r, f111v, f116r. This includes f115r, whose header reads `$H=@` | My `$H=3` filter drops f115r: 203 and 180 units |
| Several comments near one paragraph | "a second comment can supersede it" | The latest comment stays pending until a paragraph starts, then is stored on that paragraph's first line. A comment inside a paragraph is carried to the next paragraph | My "own paragraph, last wins": 213 and 192. First-line preferred: 215 and 192. Reviewed: 214 and 191. Three loci differ: f113r.22, f113r.25, f114r.24 |
| Comment before a paragraph's last line | not stated | belongs to the next paragraph | Treating it as the paragraph's own: 206 and 185, and losses 4, 3, 3 |
| Dark, dotted, denominator | "dark stars left out"; "40% or more dotted" | `dark` is a substring, so Darkish is dark. `dotted?` is dotted. The 40% test counts every star paragraph on the page, ambiguous and dark ones too, and is recomputed per edition | No change to my dot total (192) under any of these choices |
| Paragraph starts in 1b | not stated | 1b has no `<%>`, so starts come from `<$>` ends. 1c to 3b use `<%>`. In 3b the `<%>` starts equal my end-mark starts on the 19 pages; the older files were not checked this way | None |
| Plant groups | "grouped by genus" | A fixed 18-pair list. f27r counts as arum through the term `asarium`. f15r ("Saw/Some thistle?") and f66v ("Primula?") are left out | My literal keywords give 21 candidates and 18 pairs, not 18 and 14. Taking T782's table, 0 of 14 change |
| Note wording | F878 writes "Asarum europaeum" | The files read "Asarium Europeum" | "Asarum" contains `arum` as a substring, so the F878 spelling would give a literal match under a substring test. A whole-word test gives none in either spelling. The README spelling matches the data |
| Seven other IVTFF files | "neither record type" | no star or plant comment | Confirmed by count: 0 and 0 in each |

The herbal pages reproduce: 127 (95 A, 32 B), and my "apart" values equal T782's for all 14 pairs.

## What a reader should take from this

- T783's table holds. No edition changes more than 5% of either result's units under any reading I tried; the worst cases, 4.7% (default) and exactly 5.0% (the `$H=3` filter, not above the rule), are my artifact and the reviewed reading gives 2.3%.
- The comment text is stable. What changes in 1b, 1c and 1r is five paragraph starts, not star classes.
- Unit totals depend on how a comment inside a paragraph is read. The numbers 214 and 191 follow from the "carry to the next paragraph" rule, which the reports do not state. Two readings differ by one unit.
- The editions share editorial history, so agreement here shows stable comments, not independent evidence.

## Failing cases

[checks.csv](checks.csv) has 193 rows and 80 with status FAIL. Each FAIL carries `file_line`. They group as follows.

| Group | FAIL rows | What they are |
|---|---:|---|
| `unit_*` | 36 | My default rule: a 3b unit not matched in 1b, 1c or 1r (lost: no paragraph, or the four dot class changes), at the 3b or edition line |
| `conv_unit_*` | 26 | The reviewed reading: the same units lost in 1b, 1c, 1r; these are T783's own 5, 4, 4 |
| `variant_*` | 8 | Variants that do not reproduce every stated value (sensitivity) |
| `changed_dot_*`, `same_keys_both` | 4 | Artifact of the default rule, see above |
| `star_starts`, `points_units`, `dot_units` | 3 | Default-rule totals: 234, 213, 192 |
| `plant_candidates`, `plant_kept`, `plant_same_pairs` | 3 | My literal keywords, not T782's list |

## Amendments after the first run

The plan was written before any run and not committed (no commit rights here). Four changes were made afterward and each is recorded in [plan.md](plan.md): the control restriction (1), the deletion control (2), the page filter after the totals showed 82 eight-point comments on my pages against 86 stated (3), the first-line-preferred variant and the plant status rule (4). Items 3 and 4 were chosen after I saw the numbers and are exploratory. The reading of the reviewed scripts (5) came after the counts were saved.

## Reproduction

```sh
nice -n 10 python3 -I -B scripts/t1580_recount.py dl results/t1580
```

Under a second of CPU. Two runs wrote identical files.

## Files

`scripts/t1580_recount.py`, `results/t1580/{plan.md, README.md, checks.csv, counts.csv, units.csv, pairs.csv, controls.csv, controls_run1_failed.csv, controls_run2_failed.csv}`.

## Open leads

- Match units by the comment on the key line, not by the edition's paragraph start. Then the 1b, 1c and 1r losses fall to 0 and the text "missing" becomes "boundary only".
- State the carry rule for a comment inside a paragraph in T781's plan.
- Correct F878's spelling to Asarium, or say the arum call rests on a whole-word match.
