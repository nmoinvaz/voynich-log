# T1196 · Replay of T899

**Supported.** T899's gate and score were rerun unchanged. All seven CSVs are
byte-identical to results/t899, and all 14 quoted strings from F988 and T899's README
follow from the replayed values. F988 stands as logged: undecided by T899's own rule, with only
ZL3b at p ≤ .05.

This is a replay. It runs the same code on the same files, so it does not test the method or add
evidence about the manuscript. [Plan](plan.md), [issue 799](https://github.com/nmoinvaz/voynich-log/issues/799).

## Files

| file | rows | numbers | cells differing | cmp |
|---|---|---|---|---|
| margins.csv | 25 | 100 | 0 | identical |
| gate.csv | 4 | 24 | 0 | identical |
| trials.csv | 800 | 3200 | 0 | identical |
| coverage.csv | 4 | 32 | 0 | identical |
| agreement.csv | 2 | 10 | 0 | identical |
| score.csv | 2 | 26 | 0 | identical |
| decision.csv | 1 | 0 | 0 | identical |

[compare.csv.gz](compare.csv.gz) lists every cell, old beside replayed.

## Quoted numbers

Each string is rebuilt from the replayed CSVs and searched for in the old text.

| source | string | found |
|---|---|---|
| F988 | ZL 8 of 52 against 3.7 expected, MH odds 3.93, p .010 | yes |
| F988 | IT2a 8 of 52 against 5.0, 2.94, p .065 | yes |
| F988 | 13 and 12 informative strata | yes |
| F988 | only 4 of 20 shared label slots marked by either file | yes |
| README | \| ZL3b \| 13 \| 8/52 \| 8/213 \| 3.72 \| 3.93 \| .00997 \| | yes |
| README | \| IT2a \| 12 \| 8/52 \| 9/154 \| 4.99 \| 2.94 \| .06500 \| | yes |
| README | \| Labels \| 928 \| 4 \| 9 \| 7 \| 908 \| | yes |
| README | \| Running \| 23,727 \| 14 \| 36 \| 22 \| 23,655 \| | yes |
| README | \| ZL3b \| Labels \| 1,180 \| 168 \| 84 \| 0 \| 928 \| | yes |
| README | \| IT2a \| Labels \| 1,046 \| 1 \| 101 \| 16 \| 928 \| | yes |
| README | \| ZL3b \| Running \| 34,878 \| 50 \| 11,101 \| 0 \| 23,727 \| | yes |
| README | \| IT2a \| Running \| 34,491 \| 0 \| 10,619 \| 145 \| 23,727 \| | yes |
| README | \| ZL3b \| 7 \| .0407 \| 6 \| .9174 \| 186 \| | yes |
| README | \| IT2a \| 9 \| .0186 \| 3 \| .8688 \| 181 \| | yes |

## Every compared number

### score.csv

| row | column | T899 | replay | same |
|---|---|---|---|---|
| ZL3b | cells | 1744 | 1744 | yes |
| ZL3b | labels | 928 | 928 | yes |
| ZL3b | running | 23727 | 23727 | yes |
| ZL3b | label_flags | 13 | 13 | yes |
| ZL3b | running_flags | 50 | 50 | yes |
| ZL3b | informative | 13 | 13 | yes |
| ZL3b | matched_labels | 52 | 52 | yes |
| ZL3b | matched_running | 213 | 213 | yes |
| ZL3b | matched_label_flags | 8 | 8 | yes |
| ZL3b | matched_running_flags | 8 | 8 | yes |
| ZL3b | expected | 3.715893 | 3.715893 | yes |
| ZL3b | MH | 3.931516 | 3.931516 | yes |
| ZL3b | upper_p | 0.009973227641 | 0.009973227641 | yes |
| IT2a | cells | 1725 | 1725 | yes |
| IT2a | labels | 928 | 928 | yes |
| IT2a | running | 23727 | 23727 | yes |
| IT2a | label_flags | 11 | 11 | yes |
| IT2a | running_flags | 36 | 36 | yes |
| IT2a | informative | 12 | 12 | yes |
| IT2a | matched_labels | 52 | 52 | yes |
| IT2a | matched_running | 154 | 154 | yes |
| IT2a | matched_label_flags | 8 | 8 | yes |
| IT2a | matched_running_flags | 9 | 9 | yes |
| IT2a | expected | 4.988358 | 4.988358 | yes |
| IT2a | MH | 2.936385 | 2.936385 | yes |
| IT2a | upper_p | 0.06500266703 | 0.06500266703 | yes |

### gate.csv

| reading cells odds | column | T899 | replay | same |
|---|---|---|---|---|
| ZL3b 13 1 | cutoff | 7 | 7 | yes |
| ZL3b 13 1 | calls | 6 | 6 | yes |
| ZL3b 13 1 | exact_probability | 0.0406727218 | 0.0406727218 | yes |
| ZL3b 13 1 | passed | 1 | 1 | yes |
| ZL3b 13 6 | cutoff | 7 | 7 | yes |
| ZL3b 13 6 | calls | 186 | 186 | yes |
| ZL3b 13 6 | exact_probability | 0.9174302009 | 0.9174302009 | yes |
| ZL3b 13 6 | passed | 1 | 1 | yes |
| IT2a 12 1 | cutoff | 9 | 9 | yes |
| IT2a 12 1 | calls | 3 | 3 | yes |
| IT2a 12 1 | exact_probability | 0.0186306824 | 0.0186306824 | yes |
| IT2a 12 1 | passed | 1 | 1 | yes |
| IT2a 12 6 | cutoff | 9 | 9 | yes |
| IT2a 12 6 | calls | 181 | 181 | yes |
| IT2a 12 6 | exact_probability | 0.8687551597 | 0.8687551597 | yes |
| IT2a 12 6 | passed | 1 | 1 | yes |

### coverage.csv

| row | column | T899 | replay | same |
|---|---|---|---|---|
| ZL3b L | loci | 1029 | 1029 | yes |
| ZL3b L | eligible | 1180 | 1180 | yes |
| ZL3b L | absent | 168 | 168 | yes |
| ZL3b L | duplicate | 0 | 0 | yes |
| ZL3b L | family | 0 | 0 | yes |
| ZL3b L | count | 84 | 84 | yes |
| ZL3b L | partner_invalid | 0 | 0 | yes |
| ZL3b L | kept | 928 | 928 | yes |
| ZL3b P | loci | 4130 | 4130 | yes |
| ZL3b P | eligible | 34878 | 34878 | yes |
| ZL3b P | absent | 50 | 50 | yes |
| ZL3b P | duplicate | 0 | 0 | yes |
| ZL3b P | family | 0 | 0 | yes |
| ZL3b P | count | 11101 | 11101 | yes |
| ZL3b P | partner_invalid | 0 | 0 | yes |
| ZL3b P | kept | 23727 | 23727 | yes |
| IT2a L | loci | 883 | 883 | yes |
| IT2a L | eligible | 1046 | 1046 | yes |
| IT2a L | absent | 1 | 1 | yes |
| IT2a L | duplicate | 0 | 0 | yes |
| IT2a L | family | 0 | 0 | yes |
| IT2a L | count | 101 | 101 | yes |
| IT2a L | partner_invalid | 16 | 16 | yes |
| IT2a L | kept | 928 | 928 | yes |
| IT2a P | loci | 4118 | 4118 | yes |
| IT2a P | eligible | 34491 | 34491 | yes |
| IT2a P | absent | 0 | 0 | yes |
| IT2a P | duplicate | 0 | 0 | yes |
| IT2a P | family | 0 | 0 | yes |
| IT2a P | count | 10619 | 10619 | yes |
| IT2a P | partner_invalid | 145 | 145 | yes |
| IT2a P | kept | 23727 | 23727 | yes |

### agreement.csv

| row | column | T899 | replay | same |
|---|---|---|---|---|
| L | slots | 928 | 928 | yes |
| L | both | 4 | 4 | yes |
| L | ZL_only | 9 | 9 | yes |
| L | IT_only | 7 | 7 | yes |
| L | neither | 908 | 908 | yes |
| P | slots | 23727 | 23727 | yes |
| P | both | 14 | 14 | yes |
| P | ZL_only | 36 | 36 | yes |
| P | IT_only | 22 | 22 | yes |
| P | neither | 23655 | 23655 | yes |

### decision.csv

| row | column | T899 | replay | same |
|---|---|---|---|---|
| exploratory | verdict | undecided | undecided | yes |

### trials.csv

800 rows, identical line by line. Totals per arm:

| arm | total | T899 | replay | same |
|---|---|---|---|---|
| ZL3b 1x | trials | 200 | 200 | yes |
| ZL3b 1x | sum of synthetic_X | 755 | 755 | yes |
| ZL3b 1x | calls | 6 | 6 | yes |
| ZL3b 6x | trials | 200 | 200 | yes |
| ZL3b 6x | sum of synthetic_X | 1754 | 1754 | yes |
| ZL3b 6x | calls | 186 | 186 | yes |
| IT2a 1x | trials | 200 | 200 | yes |
| IT2a 1x | sum of synthetic_X | 1009 | 1009 | yes |
| IT2a 1x | calls | 3 | 3 | yes |
| IT2a 6x | trials | 200 | 200 | yes |
| IT2a 6x | sum of synthetic_X | 2072 | 2072 | yes |
| IT2a 6x | calls | 181 | 181 | yes |

### margins.csv

25 page and length cells, identical line by line:

| reading | page | length | labels | running | flags |
|---|---|---|---|---|---|
| ZL3b | f100r | 5 | 9 | 20 | 1 |
| ZL3b | f101v | 5 | 3 | 16 | 1 |
| ZL3b | f101v | 7 | 1 | 7 | 3 |
| ZL3b | f102r2 | 7 | 2 | 3 | 2 |
| ZL3b | f102v2 | 3 | 2 | 9 | 1 |
| ZL3b | f102v2 | 4 | 7 | 19 | 1 |
| ZL3b | f102v2 | 5 | 6 | 20 | 1 |
| ZL3b | f77v | 7 | 3 | 26 | 1 |
| ZL3b | f83v | 6 | 2 | 35 | 1 |
| ZL3b | f88v | 8 | 2 | 2 | 1 |
| ZL3b | f89v2 | 5 | 4 | 16 | 1 |
| ZL3b | f89v2 | 7 | 2 | 4 | 1 |
| ZL3b | f99r | 5 | 9 | 36 | 1 |
| IT2a | f101v | 3 | 2 | 11 | 1 |
| IT2a | f101v | 5 | 3 | 17 | 2 |
| IT2a | f101v | 6 | 6 | 12 | 1 |
| IT2a | f101v | 7 | 1 | 7 | 3 |
| IT2a | f102r2 | 7 | 1 | 2 | 1 |
| IT2a | f102r2 | 8 | 3 | 1 | 2 |
| IT2a | f102v2 | 4 | 10 | 18 | 2 |
| IT2a | f102v2 | 5 | 5 | 19 | 1 |
| IT2a | f102v2 | 7 | 3 | 4 | 1 |
| IT2a | f67r2 | 5 | 10 | 23 | 1 |
| IT2a | f89v2 | 4 | 4 | 23 | 1 |
| IT2a | f89v2 | 5 | 4 | 17 | 1 |

## Commands

From the worktree root: `bash scripts/t1196_run.sh`, then
`python3.14 -I -B scripts/t1196_compare.py`. [plan.md](plan.md) spells out each step.

| step | exit | seconds |
|---|---|---|
| gate | 0 | 0 |
| score | 0 | 1 |
| gate_verify_old | 0 | 0 |
| score_verify_old | 0 | 1 |
| mutate_index | 1 | 0 |

mutate_index must exit 1: it stops at the paired-index fixture and wrote no file.

## Notes

- `scripts/t1196_run.py` only moves the output folder. No old script was changed or patched.
- The solver was not called.
- coverage.csv names two columns `family`: the locus family, then the count lost to a family
  mismatch. The values are right; a reader by column name gets the second.
- T899's plan says power at fourfold odds was insufficient. No script or output of T899 holds
  those pilot numbers, so they were not compared.
