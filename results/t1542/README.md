# T1542 · Independent recount of T1131 (issue #1145)

**Supported.** Every T1131 value reproduces exactly: 12 zodiac pages, 15 groups divisible by five,
8 tens, 4 forced pages, 5 variable pages, E[D] = 29/5 = 5.8, and P(D >= 8) = 6004/84375 = .07115852
in both ZL3b and IT2a. That is above .05, so the call follows: the excess of tens is undecided once
forced tens are removed (exploratory, F561 untouched). One descriptive value from T482's report
failed under my blind reading and passes under a convention taken from T1125; it lies outside the
zodiac pages (see unstated steps, row 4).

## Acceptance criteria

| Check | Target | Observed (ZL3b = IT2a unless noted) | Verdict |
|---|---|---|---|
| Zodiac pages, `$I=Z` | 12, all with L loci in both readings | 12; IT2a own `$I=Z` names the same 12 | pass |
| T495 group sizes, file order | the 12-page table | identical, both readings | pass |
| T482b multiples of five / tens | 15 / 8 | 15 / 8 (tens on f70v1 f70v2 f71r f71v f72r1 f72v1 f73r f73v) | pass |
| 23-page frame | 17 and 16 labeled pages, 164 and 45 groups | 17 / 16, 164 / 45 | pass |
| T482 ZL3b group-size multiset | 1x126, 2x2, 3x6, 4x2, 5x5 ... 20x1 | matches under the strict flag grammar; 3x5, 4x3 if every flag is admitted | pass, fitted (row 4) |
| Page (N, k, m) | 4 x (15,2,2); (30,3,1) x3; (29,3,2); (30,3,0); (30,2,2); (30,2,0) x2 | identical | pass |
| DP equals direct enumeration | all pages | 12 of 12 | pass |
| Forced pages | 4 (f70v1 f71r f71v f72r1, one ten in every composition) | 4, same pages | pass |
| Variable pages | 5; f72r2 can hold 0, 1 or 2 | 5, same pages; f72r2 max 2 | pass |
| No possible ten | f72r3 f72v2 f72v3 | same | pass |
| Expected tens per page | 1 forced; 4/15 x3; 2/5; 3/5; 0 x3 | identical fractions | pass |
| E[D]; additional observed / expected | 29/5; 4 / 9/5 | 29/5; 4 / 9/5 | pass |
| Exact p, D >= 8 | 6004/84375 = .07115852 | 6004/84375 = .07115852 | pass |
| Call | p > 1/20 gives undecided | 6004/84375 > 1/20 | pass |
| N=15,k=2 forces one ten; N=20,k=2 gives 0 or 2 | S1, S2 | 2 compositions all with 1 ten; 0, 2, 0 | pass |
| Planted unforced ten (S4) | P(D >= 2) = 2/5, E = 7/5 | 2/5, 7/5 | pass |
| Failing mutations | exit 1 | free `m`: S1, S2, S4 fail; no `@` restart: S5 fails; exit 1 | pass |

`checks.csv` holds 33 rows: 32 pass, one `FAIL-blind` (the blind reading of the T482 size multiset),
no `FAIL`.

## What ran

| Command (from the worktree root; `DL` is `dl/ivtff`) | Exit |
|---|---|
| `python3 -I -B scripts/t1542_recount.py x y --toy` | 0 |
| `python3 -I -B scripts/t1542_recount.py x y --mutate` | 1, as required |
| `python3 -I -B scripts/t1542_recount.py DL results/t1542` (below-normal priority, seconds) | 0 |
| same run into a scratch folder, `cmp` on all five CSVs | identical |

Python 3.10.0, standard library, Fractions only (no floats). Inputs, same hashes as in T1125:
`ZL3b-n.txt` bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc,
`IT2a-n.txt` 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5.
Commits: plan d9a9b47b, blind pass 7a3808e1, flag-grammar fit c4bf62f7.

Files: [pages.csv](pages.csv) per page N, k, m, compositions, min, max, expectation, tail;
[distribution.csv](distribution.csv) exact integer counts of D; [scores.csv](scores.csv);
[checks.csv](checks.csv); [toggles.csv](toggles.csv).

## Unstated steps

Taken from reviewed text where the rule is silent; none changes a T1131 value.

| # | Step | Convention | Measured effect |
|---|---|---|---|
| 1 | Page set | ZL3b header `$I=Z` names the pages, used for both readings (T495 says `$I=Z`; T1131 says ZL header). | IT2a's own `$I=Z` headers give the same 12 pages; toggle `frame_own_header` changes nothing. |
| 2 | Group | Run of L-type loci; restarts at an `@` flag, after a non-L locus and at a page header (T1125 rule). | n/a |
| 3 | `*` and `=` flags | Do not restart a run. | `star_eq_restart` changes nothing on the 12 pages. |
| 4 | Flag grammar | Only `@ + = * & ~` or no flag; a row with another flag is skipped without interrupting the run (T1125 README, read before counting). My blind reading admitted every flag. | One row: `ZL3b-n.txt:5388` (fRos.110, flag `/`). Admitted, the fRos group at lines 5386-5389 is 4 labels, not 3, so the T482 size multiset shows 3x5, 4x3 against 3x6, 4x2. Zodiac pages hold no such row; `any_flag_admitted` changes nothing in the 12 pages. `IT2a-n.txt:3842` (flag `!`, f89v2) lies outside both frames. |
| 5 | What a label is | Every admitted L locus counts one label whatever its text. | Counting only loci with an a-z letter, braces kept or deleted, changes nothing: no zodiac locus is empty and the `{...}` loader choice is moot. |
| 6 | Locus ids | Numeric; a row with another id grammar would be skipped. | No such row in either file. |
| 7 | Ten, multiple of five | Ten is a part equal to 10; a multiple of five is a positive part divisible by 5, so tens are among them. | n/a |
| 8 | Conditioned null | Uniform over ordered positive compositions of N into k parts with exactly m multiples of five; positions free, no ordering constraint. Integer counts by part-by-part DP, checked against direct enumeration. | n/a |
| 9 | Forced and variable page | Forced: every allowed composition holds at least one ten. Variable: minimum below maximum. | n/a |
| 10 | Tail and comparison | D >= 8 includes the tie at 8; the call compares the Fraction with 1/20 exactly. | n/a |
| 11 | Page independence | Pages are independent; the two readings share the same 12 pages and the same sizes, so their agreement checks the transcription only. | p is identical in both. |

Row 4 is the one step I took from the reviewed text after my blind pass failed on it. The plan's
P6 target is a T482 value, not a T1131 value, and the plan did not name the flag grammar.
After the counts were pushed I opened `scripts/t1131_recount.py`: its locus pattern admits the same
flag set, so T1131 skips the `/` row too. T1131 imports only `argparse, csv, io, os, re, collections,
functools, fractions, itertools, pathlib`; it imports none of t184_192, t156_161, t162_169,
t051_uniformity, the t044 spectrum, the T110/T116, T421d, T055 or T074 code, or compare8.py.

## How independent

The code is my own: a fresh IVTFF reader, a part-by-part DP, direct enumeration and integer
convolution. I did not open any t1131, t1125, t495 or t482 script before the counts were pushed.
I did read, before counting, the T1131 and T1125 issues, the reports of T1131, T1125, T495 and T482,
the ledger rows and F1216, F1206 and F561. After the counts were pushed I printed lines 1-75 of `scripts/t1131_recount.py` (imports, frame,
reader) and nothing else from any reviewed script. T1131's report prints its per-page tables, forced-page
count and expectations, so the targets were not blind; the toy checks and mutations were frozen in
`plan.md` first and the targets were copied from those reports.

## Findings that bear on reading T1131

- The conditioning fixes, on each page, the observed number of multiples of five. On 15-label pages
  with two such parts the page then holds exactly one ten. This is the whole difference from T1125:
  .00011892 without the condition and .07116 with it.
- The conditioning was chosen after seeing T495's page table, as F1216 says.
- ZL and IT agree because they describe the same eight pages; p is one test, not two.

## Recommended tasks

- **T1543, sensitivity of the ten excess to the level of conditioning.** What: recompute P(D >= 8)
  with N and k fixed per page and only the total of 15 multiples of five fixed across the 12 pages,
  then with m fixed per page (this result). Why: the call moves from p .00012 to .0712 on the
  conditioning level alone, so the middle level shows where it crosses .05. Acceptance: exact
  fractions for both levels; fails if the per-page level does not reproduce 6004/84375 and the
  unconditioned level does not reproduce T1125's .00011892. Depends on: T1542.
