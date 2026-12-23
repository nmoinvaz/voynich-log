# T1331 · Independent recount of T707's opening tie by place

**Refuted on one printed digit, otherwise reproduced.** F795 and the T1331
task row give the first-line share as 3.24%. The count is 23 of 711, which is
3.2349%, so it prints as 3.23%. T707's own table shows 3.235% and the recount
matches that exactly. The 3.24% comes from rounding 3.235% a second time.
Every other deciding value matches, and the call (mixed) follows.

Under the registered rule one failing deciding row is a refutation. If the
coordinator reads the digit as a typo in the ledger text, the numbers, intervals,
gate margins and the call are all supported.

## What was run

Second reader, standard library only, own script `scripts/t1331_recount.py`
(checks in `scripts/t1331_checks.py`, T705 rows in `scripts/t1331_t705.py`).
No T707 or T658 script was imported or run. Order of work:

1. `plan.md` with tolerances and deciding rows, hashed in `plan.sha256`.
2. **Blind pass** from the report alone, with my own reading of each unstated
   step. Outputs frozen in `blind/` (`BLIND_FROZEN.sha256`) before any reviewed
   script was opened.
3. Read the reviewed loader (`t707_position.py` and the parse chain it uses),
   adopted its conventions in my own parser, reran (`convention/`).

Controls ran first in every run and all pass (`*_controls.md`): opener fixture,
role boundaries for lengths 1 to 8, exact expectation against 5,040
permutations, page multiplicity against literal duplication, a planted 2.0 x
effect found in 20 of 20, and (convention stage) a toy file for the adopted parser.

## Deciding rows, ZL3b, both languages pooled (convention stage)

| Position | Pairs / edges | Observed share | Expected share (exact E) | O/E | Interval, recount (T707) | Margin, recount (T707) |
|---|---:|---:|---:|---:|---|---:|
| 1→2 | 23 / 711 | 3.235% (F795: 3.24%, **fails**) | 1.452% (10.32129) | 2.22840 | 1.379 to 3.148 (1.383 to 3.095) | −2 (−2), not testable |
| 2→3 | 164 / 649 | 25.270% | 18.735% (121.58790) | 1.34882 | 1.223 to 1.476 (1.225 to 1.470) | +32 (+32), testable |
| Middle | 373 / 1,459 | 25.565% | 14.228% (207.58353) | 1.79687 | 1.667 to 1.921 (1.670 to 1.924) | +57 (+57), testable |
| Last (beside) | 87 / 492 | 17.683% | 10.966% (53.95153) | 1.61256 | 1.372 to 1.810 (1.370 to 1.809) | +10 (+9), testable |

Counts, exact expectations, shares and O/E match exactly. Every interval bound
is inside 4·sqrt(SE_t² + SE_o²) + 0.000005 of T707's (tolerances 0.016 to 0.20,
SE from 20 independent sets of 2,000 resamples). Gate cuts match within the
integer tolerance: ZL cuts 16, 135, 227, 64 against 16, 135, 227, 65.
The call under the recount's own gate and intervals is **mixed**: the middle
gate passes, 1→2 does not (target 14 below cut 16), and the 2→3 upper bound
(1.476) lies below the middle lower bound (1.667).

Counts of checks (`checks.csv`, 1,197 rows, 53 deciding):

| Kind | Match | Fail |
|---|---:|---:|
| Exact (counts, E, shares, O/E) | 1,049 | 0 |
| Draw-based (bounds, p, mean, SD, cut, margin, plant) | 128 | 0 |
| F795 printed digits | 19 | 1 |

The one failure: `checks.csv` row `convention,ZL3b,F795,AB,1→2,,Observed-share`,
target `findings.csv:796` (F795), own `results/t1331/convention/ZL3b_tables.md:5`.

Beside and not deciding: IT2a, A and B apart, all 28 single pairs per position,
gate plant statistics, and T705's two comparison rows
(`convention/t705_comparison.md`: cross-break 23/516, O/E 1.20335; 1→2 on break
pages 23/669, 2.23495; IT2a 27/550 and 22/680) all match T707's tables. Last
margin +10 against +9 is one count of the draw-based cut and is inside tolerance.

## Unstated steps

The report says "T658's loader" and "the same T644 paragraph build". Neither
build is described in the report or task row. The choices matter: they move ZL
edges by 1 to 4 and the 1→2 ratio from 2.23 to 2.58.

| Step | Blind choice | Reviewed convention (adopted) | Effect |
|---|---|---|---|
| Paragraph start | `<%>`, or an `@` or `*` locus; also split after `<$>` | `<%>` or an `@` locus, or a page change; `*` and `<$>` do not split | ZL paragraphs 722 against 712 |
| Words that count | first word after cleanup; `?`, `@NNN;` words kept, apostrophes dropped | only words of `[a-z]+`; the first such word sets the opener | first-line openers differ |
| Line with no such word | kept, class other | dropped, and its `<%>` flag with it | 1→2 edges 714 against 711 |
| `<->` and commas | removed, word kept whole | each splits a word | first glyph of a split line |
| `[a:b]` and `{..}` | first alternative; braces removed | same | none |
| Language and section | `$L` A or B, `$I`; any page id | `$L` A or B, `$I`; ids `f\d+[rv]\d?`, line ids digits only, type `P\w?` | none found |
| Glyph units | cth ckh cph cfh ch sh as units | same (TOK in `song_check`) | none |
| Percentile | linear | linear (numpy default) | none |
| Page draw | `randrange`, seed 13310+k | `choices`, seed 1707 | draw noise only |
| Cut | smallest count with p < .05 | 500th largest null count + 1 (same value) | none |
| Plant search | random pair swaps toward the target | enumerated swaps, random choice | none (reach 20 of 20 in both) |
| Position order, pools, null | as stated | as stated | none |

Effects are not isolated step by step: only the blind build and the adopted build
were run, so the Effect column names the likely source.

The report states position roles, the seven pairs, pools, the null and the
interval method, and those held without reading code. The paragraph build and
word eligibility are plan defects: a reader who follows the report alone gets
714, 651, 1,455 and 493 edges, and O/E 2.58 at 1→2 (`blind/ZL3b_tables.md`;
35 of 53 deciding rows fail there).
The call stays mixed under the blind build too: 1→2 untestable, 2→3 high 1.488
below middle low 1.697.

Inputs not rebuilt: T658's stored seven-pair totals and T643's stream check
(inside the reviewed code, not in the hypothesis). The ZL3b and IT2a files in
`dl/ivtff` and in the reviewed loader's folder are byte-identical (`cmp`).

## Reproduction

Two runs are byte-identical for every table and gate file and for `checks.csv`
(rerun in a second folder, `cmp`). The blind controls file differs only by the
C6 line added after the blind run (`*_controls_rerun_with_C6.md` keep the
newer output). Each run takes about 4 minutes on one process.

```sh
cd /tmp && nice -n 10 python3 -I -B ~/w934/scripts/t1331_recount.py ~/w934/dl/ivtff OUT ZL3b convention
python3 -I -B ~/w934/scripts/t1331_checks.py results/t707 results/t1331/convention results/t1331/checks.csv convention
python3 -I -B ~/w934/scripts/t1331_t705.py dl/ivtff results/t1331/convention/t705_comparison.md
```

## Files

* `plan.md`, `plan.sha256`
* `blind/`: frozen blind tables, gates, controls, `checks_blind.csv`
* `convention/`: tables, gates, controls, `t705_comparison.md`
* `checks.csv`: convention stage against T707, failing rows carry file:line
