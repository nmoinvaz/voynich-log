# T1062: independent recount of T817

**Refuted by the filed bar; T817's call and finding stand.** Every word and pair count reproduces,
but at seed 1062 four of the eight E1 and D values differ from T817's by .001. The difference is
the 999 null draws: on T817's own draws this loader gives all eight to 12 decimals.

## Judged cells

Counts are eligible words and pairs 1 apart. "Seeds" is how many of 21 seeds round to T817's
value. "Exact" is the value with the null mean computed over all exchanges instead of drawn.

| Reading | Words | Pairs | Value | T817 | Seed 1062 | Result | Exact | Seeds |
|---|---:|---:|---|---:|---:|---|---:|---:|
| ZL, certain spaces | 15,363 | 11,899 | E1 | +.067 | .066220 | **fail** | .066643 | 14 |
| | | | D | +.066 | .065088 | **fail** | .065559 | 13 |
| ZL, doubtful spaces joined | 13,746 | 11,236 | E1 | +.074 | .074411 | pass | .074690 | 11 |
| | | | D | +.069 | .069446 | pass | .069752 | 8 |
| IT2a, all pairs | 15,066 | 12,540 | E1 | +.096 | .095939 | pass | .095865 | 18 |
| | | | D | +.093 | .093803 | **fail** | .093363 | 17 |
| ZL, all pairs | 15,363 | 12,815 | E1 | +.095 | .094721 | pass | .095040 | 19 |
| | | | D | +.097 | .096092 | **fail** | .096499 | 12 |

- All eight round to T817's values in 4 of 21 seeds.
- The standard error of one 999-draw value is about .0003, against a rounding half-width of .0005.
- The exact values have no draw noise and still round differently in three cells: joined E1 .075 and
  D .070, ZL all D .096.
- p is .001 in every reading at every seed. ZL certain E1 is at least .066, over the floor of .0475,
  and D stays over E1/2. No call depends on the seed.

## Unstated steps

Steps that T817's and T806's plans leave open, under the reviewed code's convention. The change is
the largest over the four readings, measured on exact values.

| Step | Convention taken | Other reading tried | Pairs | E1 | D |
|---|---|---|---:|---:|---:|
| Paragraph-first line, for the exchange cell | line carrying `<%>` | page's first B line | 0 | .0081 | .0024 |
| Words the line-position means come from | eligible words | all readable words | 0 | .0018 | .0016 |
| Word left empty by dropping marks, or `[:x]` | kept, unread | removed | 0 | 0 | 0 |
| Drawing gap at a line's start or end | bars no word | bars the word beside it | 0 | 0 | 0 |
| Whitespace in the text | a separator | dropped | 0 | 0 | 0 |
| Denominator of E_k | observed residuals | not tried | | | |
| Ties in p | at least observed - 1e-12 | none needed: D beats every draw by .027 or more | | | |

`unstated.csv` also toggles the steps the plans do state. There, splitting benched gallows moves D by
up to .017 and dropping paragraph-first from the cell moves E1 by up to .012.

## How independent

- `plan.md` was pushed before any check, and the first output (`blind/`) before any reviewed script
  was opened. T817's published numbers were known from its README.
- The blind output is identical to the final `cells.csv`. The reviewed conventions for empty words,
  edge gaps and whitespace were adopted afterward and changed no number.
- The statistic is written from the plans in standard-library Python. No reviewed script is imported.
- The replay of T817's draws uses numpy's generator as rebuilt for T1010 (`scripts/t1010_recount.py`).
- The gate arms were not rerun.

## Disagrees with the text

The #420 gate fill says "1,634 of 23,188" B spaces. 23,188 is B's word count. The words have 20,490
spaces between them, of which 1,634 are doubtful (7.97%, the 8.0% of the hypothesis), plus 220
drawing gaps. `plan.md` here repeats that wording. No number depends on it.

## Files

| File | What |
|---|---|
| plan.md | rule for this recount, frozen before any check |
| blind/cells.csv | first output |
| cells.csv, seeds.csv | recount at seed 1062 and 20 further seeds |
| checks.csv | every check; failing rows name `file:line` |
| replay.csv | the same words under T817's own draws |
| spread.csv, unstated.csv | seed spread and convention toggles |

```sh
py -3.10 -I -B scripts/t1062_recount.py DL results/t1062 --seeds 20   # about 18 min
py -3.10 -I -B scripts/t1062_compare.py DL results/t1062 results/t1062  # about 3 min
```

Both were run twice at below-normal priority, one process. All six CSV files are byte-identical.
