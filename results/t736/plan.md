# T736 plan: is the restart tie after a plant stem shared by every hand and section?

Fixed before any observed value. The inventory below counts pairs and pages only. The gate phase gives each group's exact expectation, 10,000 exchanged totals and the plants; it counts the seven pairs in no real group. `score` runs after the gate is pushed.

## Rule

- Manuscript statistics only. ZL3b-n primary, IT2a-n beside, each on its own T721 post-stem pairs (452 in ZL3b, 465 in IT2a).
- Groups, each pair by its page: hand is the reading's own `$H`; section is ZL3b's `$I` (t459 `page_info`), for both readings; Currier language is the reading's own `$L`. A page with no value is left out of that family. Hands and sections are the two families of the verdict; Currier A against B is beside.
- Statistic, null and p are T721's, per group, with `Random(736)` restarted for each group: the seven-pair total of the group's pairs, exchanges within pages (10,000 draws), upper-tail p = (1 + #draws at or above)/10,001, page-bootstrap interval (2,000 draws, seed 736).
- Gate per group, on exchanged data only: plant round(1.37 x the group's exact expectation) into 20 exchanged copies of the group's own pairs; testable if at least 16 of 20 are detected at p < .05. A group with fewer than 20 pairs is not gated and is untestable.
- Verdict per family, from its testable groups: untestable if fewer than two; shared if every testable group has p < .05; one group's if exactly one does; otherwise mixed (this includes none of them). The overall call is the family verdict when hands and sections agree and mixed when they differ.
- Beside, descriptive: Currier A and B with their own gates and verdict; O/E per pair per group; same-glyph O/E (C, o, d, y, H) per group; counts for ungated groups.

## Groups (pairs and pages, `inventory.md`)

| Reading | Family | Group | Pairs | Pages |
|---|---|---|---:|---:|
| ZL3b | hand | 1 / 2 / 3 / 5 | 314 / 103 / 11 / 24 | 66 / 14 / 3 / 4 |
| ZL3b | section | H / B / P / C | 394 / 45 / 12 / 1 | 78 / 4 / 4 / 1 |
| ZL3b | currier | A / B | 314 / 138 | 66 / 21 |
| IT2a | hand | 1 / 2 / 3 / 5 | 333 / 97 / 11 / 24 | 69 / 14 / 3 / 4 |
| IT2a | section | H / B / P / C | 392 / 39 / 33 / 1 | 79 / 3 / 7 / 1 |
| IT2a | currier | A / B | 333 / 132 | 69 / 21 |

Hand 3 (11 pairs) and ZL3b's sections P and C fall under the floor. The pairs on a group's pages add back to the 452 (465) except pages with no value.

## Checks

`fixture` covers the grouping (hand, section, language, missing values), the verdict cases (shared, one group's, mixed, untestable, an untestable group left out) and the overall call, plus T721's fixture. Mutations `groups` (every pair in hand 1) and `cut` (15 detections) fail it. `score` stops if the pairs of ZL3b differ from T721's score (49 of 452 pairs' total, E 31.4), or if a family's groups do not add back to its pairs.
