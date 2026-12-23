# T1356: independent recount of T166 (reading disagreement by hand and section)

## Verdict

**Supported.** Under the reviewed code's conventions every deciding value matches: all 11 group
word counts, all 11 shares, both chi-squares, both p values, both calls (28 checks, 0 fail,
`checks.csv`). The report's text alone does not give these numbers (see the unstated-steps table).

## What was run

- `scripts/t1356_recount.py` (stdlib; own parser, no import of the reviewed script or its imports).
- Blind recount first, from the report and task row only, saved before the reviewed code was read:
  `blind_split_groups.csv`, `blind_drop_groups.csv`. It failed to match (hand 1: 6,882 words, 9.4%,
  against 6,598, 7.2%).
- Then the reviewed code's conventions (`code_groups.csv`, seed 1356, 500 draws), the deciding run.
- Exploratory, after the verdict rule was fixed: seed 3 at 500 draws (`code_seed3_groups.csv`) and
  20,000 draws (`code_20000_groups.csv`).
- `scripts/t1356_checks.py` writes `checks.csv`. Two runs of the deciding recount were byte-identical.
- Data: `dl/ivtff/ZL3b-n.txt` and `IT2a-n.txt`; sha256 equal to the copies under `voynich_20261028/data/`.

## Results (reviewed conventions)

| Group | Target words | Own words | Target share | Own share |
|---|---:|---:|---:|---:|
| hand 1 | 6,598 | 6,598 | 7.2% | 7.2% |
| hand 2 | 7,353 | 7,353 | 6.6% | 6.6% |
| hand 3 | 7,388 | 7,388 | 7.0% | 7.0% |
| hand 4 | 343 | 343 | 17.8% | 17.8% |
| hand 5 | 697 | 697 | 12.5% | 12.5% |
| section B | 4,410 | 4,410 | 4.8% | 4.8% |
| section C | 445 | 445 | 17.5% | 17.5% |
| section H | 7,716 | 7,716 | 7.5% | 7.5% |
| section P | 1,180 | 1,180 | 11.4% | 11.4% |
| section S | 7,216 | 7,216 | 6.8% | 6.8% |
| section T | 1,479 | 1,479 | 8.7% | 8.7% |

| Statistic | Target | Own (seed 1356, 500) | Own (seed 3, 500) | Own (seed 1356, 20,000) |
|---|---:|---:|---:|---:|
| hand chi-square | 90 | 89.78 | 89.78 | 89.78 |
| hand p | 0.006 | 0.002 (floor) | 0.006 | 0.0011 |
| section chi-square | 166 | 165.57 | 165.57 | 165.57 |
| section p | 0.002 | 0.002 (floor) | 0.002 (floor) | 0.00005 (floor) |

Hand p tolerance was 0.006 +/- 0.0118 (own SE 0.002); 0.002 is inside it. Section p is at the floor on
both sides. Both calls (dependent, p < 0.01) follow. The hand p of 0.006 is one draw outcome: with
20,000 draws it is about 0.001, so the call does not rest on Monte Carlo noise. Seed 3 (the reviewed
seed) reproduces 3/501 = 0.005988 exactly.

Other counts: 5,214 lines in both files with a P-type locus compared per blind run; under the reviewed
parse 4,118 lines are compared and 2,815 have equal word counts, over 205 pages.

## Unstated steps (reviewed code's convention, judged under it)

Each is a plan or report defect, not a failing check.

| # | Step | Reviewed code | Blind choice | Effect of the blind choice |
|---|---|---|---|---|
| 1 | Which loci | P-type lines only, locus regex `scripts/t162_169.py:12` | all lines | extra words from labels and circular text |
| 2 | `<->` | becomes a word break, `:19` | removed, word joined | word counts and equal-count lines differ |
| 3 | Commas | split words like dots, `:20` | split (also tried: dropped) | dropped commas lose 407 equal lines |
| 4 | `[a:b]`, `{x}` | first alternative; braces removed, `:21,23` | same | none |
| 5 | Words with `?`, `@NNN;`, apostrophes, digits | dropped from the word list in both files before counting, `:24` | kept | with steps 1 and 2: equal-count lines 3,894 to 2,815; hand 1 6,882 to 6,598 words |
| 6 | Equal-count test | after step 5 | before | as step 5 |
| 7 | Small groups | groups under 300 words are not listed but enter chi-square and permutation, `:149,152`: hand `?` (269 words, 6.3%), section A (202 words, 14.9%) | only listed groups | chi-square without them: hand 89.29 (prints 89), section 149.48 (prints 149); printed 90 and 166 need them |
| 8 | Hand `@` | header regex `\w+` does not match `@`, so hand is `?`, `:17` | n/a | hand `?` group |
| 9 | Page label shuffle | page-level, seed 3, 500 draws, hits where chi >= observed, p = (1+hits)/501, `:123-133` | same, seed 1356 | hand p differs by draw only |
| 10 | Chi-square | Pearson on 2 x k with pooled rate (same as `:125-127`) | same | none |

Blind totals for reference (comma split): hand chi-square 754, section 309. They differ from the
target because of steps 1, 2 and 5.

## Plan and report defects

- The report's tables list five hands and six sections, but the chi-squares and p values include a hand
  `?` group and section A that the tables omit (step 7). The stated rule does not say so.
- The task row cites `results/t162_169.md` lines 31 to 48. The T166 table is at lines 35 to 47.
- Dropping words that contain `?` or markup (step 5) is not in the report. Together with steps 1 and 2 it takes equal-count
  lines from 3,894 (blind) to 2,815, and "words read differently" excludes every uncertain word.

## Files

`plan.md`, `blind_*`, `code_*`, `checks.csv`, `README.md`; scripts `scripts/t1356_recount.py`,
`scripts/t1356_checks.py`.

Run: `python3 -I -B scripts/t1356_recount.py dl/ivtff results/t1356 code code 500` then
`python3 -I -B scripts/t1356_checks.py results/t1356`.
