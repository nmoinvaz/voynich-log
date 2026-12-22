# T961 · Independent recount of T954's disputed word cuts

**Verdict: supported.** Every count T954 states reproduced exactly from plan.md, README.md, the rule on #557 and
the GC key as data, without opening T954's or T442's scripts. All 961 sites match T954's sites.csv one for
one, with the same RF mark at each (compared after the recount was run).

Issue [564](https://github.com/nmoinvaz/voynich-log/issues/564). Plan: [plan.md](plan.md), committed and pushed
(77a113ea) before any count. Script: scripts/t961_recount.py. Runner surface-laptop-4, Python 3.10 standard
library, below-normal priority, one process. Two full runs and two sweeps were byte-identical.

## Results

| Source | Mark | Lines | Sites | RF joined | RF comma | RF dot | Joined |
|---|---|---:|---:|---:|---:|---:|---:|
| ZL | All | 125 | 131 | 118 | 13 | 0 | 90.08% |
| ZL | Definite | 12 | 12 | 0 | 12 | 0 | 0.00% |
| ZL | Doubtful | 113 | 119 | 118 | 1 | 0 | 99.16% |
| GC | All | 577 | 830 | 635 | 195 | 0 | 76.51% |
| GC | Definite | 176 | 195 | 0 | 195 | 0 | 0.00% |
| GC | Doubtful | 460 | 635 | 635 | 0 | 0 | 100.00% |

| Eligibility step | Excluded | Remaining | T954 |
|---|---:|---:|---|
| Shared numeric P keys | 0 | 4,119 | same |
| Drawing gap in any reading | 616 | 3,503 | same |
| Empty or nonalphabetic after rendering | 572 | 2,931 | same |
| Different letter streams | 1,137 | 1,794 | same |

Also reproduced: 680 eligible lines hold a site; 961 site decisions (131 + 830); 207 definite cuts, all kept as
commas; 753 of 754 doubtful cuts joined; no cut became a dot; no disputed offset fell inside a GC unit; the
only exception is ZL's comma on f89v2.22 after letter 52 (ZL3b-n.txt:5899), which RF kept as a comma. Beside,
not decisive: 4,119 common ZL/RF keys, equal token counts .732, 24,507 compared tokens, word identity .933.
Both All rows pass two thirds with at least 50 sites, so supported by the stated verdict table.

checks.csv: 0 failing cases (every row pass, no file:line to list). The counts were also made a second way
(separator attached to each letter, offsets from per-letter arrays); both agree on all 961 sites.

## Fixtures

Toy lines cover: following ZL alone, joining all, mixed marks, drawing breaks (also at a line edge), a high
code, a missing key, a duplicate key, a cut inside a multi-letter GC unit, and 7 threshold boundaries. The
inverted-RF mutant changes the join count from 2 to 0, so it fails as required.

First run: five fixture rows failed because my toy GC lines used `y`, which the GC table maps to `r`, so the
toy letter streams differed. I fixed that after the real counts had been seen. It changes no real count; the
real-data rows were identical before and after.

## Unstated steps

Each default was swept one at a time (unstated.csv, two runs identical). "Failing" is the number of checks.csv
rows that fail under the variant.

| Step | Default taken | Variants and effect |
|---|---|---|
| Numeric folio | `f` digits [rv] optional digit (T442 pattern) | Without the optional digit: 21 fail (1,622 eligible). Any non-fRos page: identical |
| Line kind | type P, no suffix | Not swept |
| Tags | strip all except the two drawing gaps | Keeping them: 16 fail (1,081 eligible), as `<%>`, `<$>` make lines nonplain |
| Alternatives | first of `[a:b]` | Second: 15 fail |
| Braces | drop the braces, keep contents | Drop contents: 16 fail |
| Empty tokens | dropped | Kept: identical |
| Repeated separators | dot wins | first, last, comma wins: identical (never arises on eligible lines) |
| GC unit | `@digits;` or one character | Not swept |
| Unmapped GC unit | `?` | Keeping the unit text: identical, since the line is nonplain either way |
| Plain test | `[a-zA-Z]+` | `[a-z]+`: identical |
| Letter stream | lowercase | Not swept |
| Cut at line edge | ignored | Not swept |
| Baseline identity | exact | Fold case: identical |

Steps read from the plan alone: the exclusion order, offsets counted in letters, interior offsets on GC unit
boundaries only, dot definite and comma doubtful, RF joined when it has no separator at the offset.
Steps I filled in: the GC unit definition and the type-P filter. The plan says "the reader" for T442's text rules; I
rebuilt them from its one-line description. Four defaults change real counts when varied: the numeric folio
pattern (optional digit needed; f89v2 has one), tag removal, the alternative taken and brace contents. All four
follow the plan's wording ("first alternative, keep brace contents, remove comments and tags").

## Differences from T954

None in counts or sites. After the recount, T954's reader (scripts/t442_ivtff.py) was seen to take every
locus mark `@+*=~&/!` and any type `[A-Z]\w?`; mine takes any mark and type P with no suffix. On this data both
give the same 4,119 shared keys.

## Files

scripts/t961_recount.py, scripts/t961_unstated.sh, results/t961/{plan.md, sites.csv, summary.csv, coverage.csv,
checks.csv, unstated.csv, README.md}.
