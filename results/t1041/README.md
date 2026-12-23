# T1041: recount of T922 (issue #644)

**supported.** All six B counts and both A shares reproduce. The B cells are 7,989 units, 1,294 moved, 1,039 tied (ZL3b) and 7,686, 1,142, 978 (IT2a). Both B shares exceed 5%, so T922's refuted call also reproduces.

| Reading | Section | Units | Moved | Share | Tied | Return | Other | Newly outside |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | B | 7,989 | 1,294 | 16.20% | 1,039 | 378 | 916 | 0 |
| IT2a | B | 7,686 | 1,142 | 14.86% | 978 | 378 | 764 | 1 |
| ZL3b | A | 2,523 | 398 | 15.77% | 330 | 140 | 258 | 2 |
| IT2a | A | 2,264 | 331 | 14.62% | 290 | 123 | 208 | 0 |

[checks.csv](checks.csv) has 8 deciding rows, 85 rows beside and 14 controls. All pass with no failing case. Every column of T922's `summary.csv`, `pages.csv` and `gate.csv` matches.

## Unstated steps

Neither plan states these. Each was taken from the reviewed reader, then flipped alone. Cells show units / moved. The native B values are 7,989 / 1,294 and 7,686 / 1,142.

| Convention taken | If flipped | ZL3b B | IT2a B |
|---|---|---:|---:|
| Section is the header's `$L` | `$I=B` | 2,211 / 384 | 2,240 / 344 |
| `[a:b]` reads a | reads b | 7,984 / 1,301 | same |
| `{x}` keeps x | dropped | 8,024 / 1,326 | same |
| `,` splits words | joins them | 7,001 / 942 | same |
| `<->` counts only between kept words | anywhere in the line | same | same |
| `<~>` is not a gap | a gap | same | same |
| A word with other characters is dropped | kept | 8,117 / 1,349 | 7,702 / 1,149 |
| Its line is kept | line dropped | 7,398 / 1,207 | 7,561 / 1,121 |
| cth, ckh, cph, cfh, ch, sh are one glyph | every letter is one | 8,105 / 1,240 | 7,733 / 1,058 |
| Same list | only ch | 8,106 / 1,264 | 7,782 / 1,112 |
| Only `f<n>r/v` pages | fRos too | 7,991 / 1,294 | same |
| Only P loci | all loci | 7,915 / 1,279 | 7,610 / 1,133 |
| Paragraph ends at `<$>`, starts at `<%>` or `@` | neighbor lines on a page | 8,945 / 1,502 | 8,595 / 1,307 |

`<->` excluding the line at all is stated. Ignoring it gives 8,773 / 1,407 and 8,415 / 1,240. All flips are in [sensitivity.csv](sensitivity.csv). Every one leaves both B shares between 13.4% and 17.4%, so the 5% call does not depend on them.

## Notes on the text

- "Section B" is Currier language B (`$L`), not the illustration section `$I=B`. The units differ by more than a factor of three.
- Moved totals hide the tie convention. Sending a tie to the earlier word gives 1,280, 1,152, 405 and 331 moved on the same units. IT2a A's total is unchanged although 66 units flip.
- Every unit tied at width one moves under either tie direction. The flips are units whose only crossing is exactly at 1/2 or 3/2.
- T922's README claims hold: no unit both returns and moves elsewhere, every return ties with word k+1 at width one, and every tie moves.

## How independent

- `plan.md` was pushed at 5d699ac5 and the recount at 16a547bf, before t922_*.py or results/t922/*.csv were opened.
- The target numbers were known from the issue and the T922 README.
- Before the plan I read the shared reader: t328 `lines`, t348 `offsets`/`cover`, t357, vx `glyphs`, and t768_echo.py lines 1-110. After the plan I read its lines 110-200 for the input paths. The parse is therefore not independent; the unstated-steps table shows what rests on it.
- The geometry was written from the plans: exact rational widths, checked against integer partners at 1/2, 1 and 3/2 on every unit.
- A first control compared moved totals under the shifted boundary and failed on IT2a A because 33 losses and 33 gains cancel. It now compares unit by unit.

## Run

Python 3.10.0, standard library, one process. Two runs gave byte-identical CSV files. From the worktree root:

```sh
python -I -B scripts/t1041_recount.py <dl> results/t1041
python -I -B scripts/t1041_compare.py <dl> . results/t1041
```
