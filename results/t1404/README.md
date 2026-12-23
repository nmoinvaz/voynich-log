# T1404 · Recurrence of zodiac label words

**Recount supported.** All deciding values reproduce. F201 remains
**refuted under the filed rule**. A recurring type qualifies if it occurs
on at least three distinct pages in its group.

| Tokens per type | Zodiac | Other labels | Zodiac rate required by T199 |
|---|---:|---:|---:|
| 3–5 | 7/10 (70%) | 20/27 (74%) | 148.15% |
| 6 or more | 1/1 (100%) | 5/5 (100%) | 200% |
| Pooled | 8/11 (73%) | 25/32 (78%) | 156.25% |

**The twofold threshold is unreachable with these comparison rates.**
Even if every eligible zodiac type appeared on three pages, its share
could reach only 100%. The retained transcription also shows a slightly
lower pooled zodiac rate, but one label changes the direction under a
different brace convention. These counts cannot rule out a particular
meaning for the labels.

[Checks by value](checks.csv) · [Type counts by page](keep/types.csv) ·
[Exact thresholds](keep/decisions.csv) · [Frozen plan](plan.md)

## What was counted

| Group | Panel IDs | Label loci | No readable word | Multiword loci | Tokens | Types | Types with at least three tokens |
|---|---:|---:|---:|---:|---:|---:|---:|
| Zodiac | 12 | 299 | 7 | 41 | 342 | 278 | 11 |
| Other | 44 | 593 | 22 | 73 | 668 | 507 | 32 |

The [page inventory](keep/pages.csv) uses the illustration field
`$I=Z` for zodiac and all other labeled pages for comparison.
The page unit includes the panel suffix. The zodiac IDs span seven
folio sides. Each readable word in a label locus enters separately.
The comparison does not distinguish peripheral labels from ring
positions or establish one label per day.

| Folio side | Zodiac page IDs in file order |
|---|---|
| f70v | f70v2, f70v1 |
| f71r | f71r |
| f71v | f71v |
| f72r | f72r1, f72r2, f72r3 |
| f72v | f72v3, f72v2, f72v1 |
| f73r | f73r |
| f73v | f73v |

The [ranked list](keep/ranking.csv) matches the report through every tie.
The three zodiac types missing the coverage threshold are `otar`,
`okaly` and `ary`. Repeated tokens on the same page count toward
frequency only. A second tally from distinct spelling-page combinations
checks the [frequency breakdown](keep/frequencies.csv).

## Loader sensitivity

Keeping letters inside braces reproduces the published table and ranks.
The [deletion reading](discard/summary.csv) changes the descriptive
comparison. The filed decision stays the same.

| Reading | Zodiac tokens | Zodiac recurrence | Other tokens | Other recurrence |
|---|---:|---:|---:|---:|
| Keep enclosed letters | 342 | 8/11 (73%) | 668 | 25/32 (78%) |
| Delete enclosed letters | 344 | 9/11 (82%) | 669 | 25/32 (78%) |

Of the [14 changed loci](brace_changes.csv), the one that changes
recurrence is f72r2.17 (`ZL3b-n.txt:3673`). The spelling `otar{cr}`
becomes `otarcr` when the letters are retained. Deleting the enclosed
letters gives `otar`, adding a third page to f70v2 and f71v.
It also moves `otar` ahead of `oky` in the ranking. The final column
of checks.csv gives the deletion value for every comparison.

## Unstated steps and text slips

[Full audit with sources and effects](unstated.csv). References are at
base `1d972c865d66ad878d458241589d344ac4c116f7`.

| Source | Reviewed convention and effect |
|---|---|
| `scripts/t093_094_145_146_148.py:61–68` | Numeric panel and locus IDs only. The named fRos panel is excluded. Resolve first alternatives, split commas, dots and drawing breaks, then retain lowercase words of any length. |
| `scripts/anomaly_map.py:13–18`, `scripts/t193_200.py:119–126` | Group by illustration code and full panel ID. Count spellings independently within each group. The same spelling can qualify in one group only. |
| `tasks.csv:200`, `results/t193_200.md:54–57` | “Matched by token count” means broad count bands. Four of the five other-label types in the upper band are single letters. The two groups have different exact frequency distributions. |
| `scripts/t193_200.py:124–134` | Pool numerators and denominators across bands. Resolve equal counts by first appearance. There are no random draws. |
| `findings.csv:202`, `tasks.csv:200` | The rule asks for twice the comparison share. The function reports the measurements and leaves the decision to the ledger. |

**Ledger rotation.** The question and rule columns shift one row
across `tasks.csv:198–201`. The report and finding agree on T198.
Only its zodiac recurrence values were scored. No numerical slips
were found.

| Subject | Task row | Report section and line | Finding and line |
|---|---|---|---|
| Leaf vs opening | T197 | T200, results/t193_200.md:36 | F199, findings.csv:200 |
| Label openings | T198 | T197, results/t193_200.md:43 | F200, findings.csv:201 |
| Zodiac recurrence | T199 | T198, results/t193_200.md:50–59 | F201, findings.csv:202 |
| Second words | T200 | T199, results/t193_200.md:61 | F202, findings.csv:203 |

## Independence and verification

I did not write the original study. T1396 displayed the T198 function
in the shared file, so the first pass was not fully blind. I pushed
the plan at `0f82246b` and committed the fixtures at `c3570192`
before scoring. I committed the [first counts](blind/summary.csv)
at `6cde72af` before reopening the original source or its dependencies.
I imported and ran none of that code. The first and reviewed parsers
agree on every retained label token in order.

Counts, ranks, spellings, bands and calls must match exactly.
Shares must round to the same whole percent. Tolerances in checks.csv
are in percentage points for shares. The four inferred hit counts
are diagnostics. The decision uses the unrounded fractions.

| Check | Passed | Failed |
|---|---:|---:|
| Deciding fields | 53 | 0 |
| Inferred band numerators | 4 | 0 |
| Fixture and mutation pairs | 3 | 0 |
| Byte-identical generated CSVs | 25 | 0 |

## Reproduction

Input is `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`
([digest](blind/input.csv)). Run from the worktree root with `PY`
set to the path of a 3.10 interpreter. Use the standard library and
one process at niceness 10. The source audit is manual.

```sh
set -e
data=~/Source/voynich-log/dl/ivtff
for file in scripts/t1404_*.py
do
    nice -n 10 "$PY" -I -S -B "$file" --verify
    code=0
    nice -n 10 "$PY" -I -S -B "$file" --mutate || code=$?
    test "$code" -eq 1
done
for pass in one two
do
    out=results/t1404/$pass
    nice -n 10 "$PY" -I -S -B scripts/t1404_blind.py "$data" "$out/blind"
    nice -n 10 "$PY" -I -S -B scripts/t1404_review.py "$data" "$out"
    nice -n 10 "$PY" -I -S -B scripts/t1404_checks.py "$data" "$out"
    for group in blind keep discard
    do
        diff -r "results/t1404/$group" "$out/$group"
    done
    cmp results/t1404/checks.csv "$out/checks.csv"
    cmp results/t1404/brace_changes.csv "$out/brace_changes.csv"
done
```
