# T952 · Does an independent recount reproduce T934's line phase?

**Supported.** Rebuilt from the #537 rule, T934's README and T784's plan with the standard library, every
decisive number matches: pages, starts, X, E, upper p, critical X, exact size and power, in both readings.
The recount also reproduces the quire 20 split, the margins hash and the sampled gate calls.

[Plan](plan.md) · [checks](checks.csv) · [score](score.csv) · [pages](pages.csv) · [unstated sweep](unstated.csv)

| Quantity | ZL3b-n T934 | ZL3b-n recount | IT2a-n T934 | IT2a-n recount |
|---|---:|---:|---:|---:|
| Pages (variable) | 48 (40) | 48 (40) | 56 (43) | 56 (43) |
| Starts tested | 264 | 264 | 281 | 281 |
| X | 135 | 135 | 146 | 146 |
| E | 134.57 | 134.57 | 144.04 | 144.04 |
| Upper p | .5038 | .5038 (.503815) | .4267 | .4267 (.426708) |
| Critical X | 148 | 148 | 158 | 158 |
| Exact size | .042948 | .042948 | .042112 | .042112 |
| Exact power | .895780 | .895780 | .908494 | .908494 |
| Null / plant calls of 200 | 9 / 185 | 9 / 185 | 7 / 181 | 7 / 181 |

Neither reading reaches p .05, so the recount agrees with T934's call that the line phase is refuted at the
tested strength. Size is below .05 and power above .80 exactly (integer fractions), in both readings.

## What was run

Python 3.10, `python3 -I -B scripts/t952_recount.py DATA OUT` and `scripts/t952_unstated.sh DATA OUT`, one
process at below-normal priority, each under a second. Two runs gave byte-identical pages.csv, score.csv,
checks.csv and unstated.csv. Exit codes 0. T934's and T784's code was opened only after the recount ran.

- X counted two ways: from prefix sums and from explicit line numbering within each page (equal).
- Page laws counted two ways, by dynamic programming over (odd, even) counts and by gap compositions of the
  even lengths around the odd ones. They agree on all pages of both readings.
- Both laws match exhaustive permutations on 820 toy cases (ties, all-even interiors, both first parities,
  `m` from 2 to 6). The mutant that counts the last start differs from the exhaustive count on 123 of 243
  length lists.
- Probabilities are integer fractions. Comparisons with .05 and .80 are exact.
- The `quire 20` and `other` rows (206/58 and 210/71 starts) match T934's descriptive table.
- The page inventory matches: all 48 ZL pages qualify in IT2a, 18 shared pages differ in paragraph count and
  8 pages qualify only in IT2a.

## Unstated steps

The default is what I fixed in the plan before counting. Effect is the change in the decisive numbers when
only that step is changed ([unstated.csv](unstated.csv)). After the recount I read T784's `load` and T934's
gate to name where each default lines up. None of the defaults was fitted to T934's numbers.

| Step | Default | Alternative and effect | T784/T934 code |
|---|---|---|---|
| Line kind | P loci only | All kinds: ZL X 134, IT X 145, E, critical X and hash fail | P only |
| Hand and language | `$H` 1 to 5, `$L` A or B | Any hand with a tag: ZL 51 pages 285 starts X 144 p .5865, IT 59/302/155 p .5099 | same |
| Numeric folio | `f` digits, r or v, optional digit (keeps f67r1) | No digit suffix: ZL 42/250/128, IT 50/264/137. Every folio but fRos: no change | `f[0-9a-z]+` (lowercase, so fRos drops) |
| Comment before `<%>` | removed before testing for a start | Kept: ZL 46 pages, 260 starts, X 132; IT unchanged | `<%>` anywhere in the line |
| Paragraph end | `<$>`, else next start or page end | Next start or page end only: no change | `<$>` closes, line count stops |
| Lines between `<$>` and next `<%>` | not numbered | Attached to the previous paragraph: no change | not numbered |
| Line's page | last page header | Locus page must equal header: no change | locus page must be a known header |
| Locus mark | any | none tested; no locus carries a suffix in either file | `[@+*=&-]` |
| Margins hash input | repr of sorted list of (page, first mod 2, interior count, odd interior count) over all qualifying pages | repr of a tuple, or variable pages only: both differ | list over all pages |
| Sample draw | `randrange(total)` over ascending X | `randint`: same; `int(random()*total)`: calls differ | `randrange` |
| Call rule | X at least the critical X | Strictly greater: calls differ | `x >= cut` |

Conventions that decide the decisive numbers: P lines only, the H and L filter, the folio digit suffix and
comment stripping. Each is stated in T934's plan or the #537 rule or T784's plan; none came from T934's code.
The hash form and the draw form are not stated and are fixed by T934's reported digests and call counts, so
the match on them is a check on T934's code reading, not independent confirmation.

## Disagreements with the text

None found. The README's "Starts one, two and the final start are fixed" and "expected share can differ from
one half" hold (E is 134.57 of 264 and 144.04 of 281).
