# T967 plan: independent recount of T951 (#570)

Sources read before this plan: #554 (body and comments), results/t951/plan.md and README.md.
No T951 script, no parser it names and no other T951 result file has been read.

## Checks, for ZL3b and IT2a

| Check | Passes if |
|---|---|
| B tokens, lines | equal to 23002, 2466 and 22797, 2466 |
| N | equal at 4 significant figures |
| Shuffle mean | within 5% of .00930 and .00911 |
| z | within .5 of -0.24 and +0.32 |

N and the shuffle mean are compared with results/t951/results.csv, opened by the check step only
after the recount is written. Where that file has no more digits, the issue's figures are used.

Verdict: supported if all pass, refuted if one fails under the reviewed code's parse, with a case,
undecided if a check cannot run.

## Defaults for unstated steps, fixed before the first run

| Step | Default |
|---|---|
| B page | page header has $L=B |
| P line | locus type starts with P, any subtype |
| Comments and tags `<...>` | removed; `<->` and `<~>` are gaps |
| `[a:b]` | first reading |
| `{...}` | braces removed, content kept |
| Case | lowercased |
| Unreadable word | any character left outside a-z; the word is dropped and the line closes up |
| Empty line | not counted |
| Commonest-type ties | order of first appearance |
| Line edge | no neighbor is counted |
| Place key | 0-based, (min(i, 5), min(n-1-i, 3)) |
| Pooled shares | over all tokens at the key that have a neighbor on that side |
| Likeness | dot product of unit vectors; a zero row stays zero |
| Ties among the 10 | commoner target first |
| Eligible | other targets differing in first and in last unit |
| Shuffles | 100, `Random(f'967:{reading}')`, each line shuffled in file order |
| z | sample sd (n-1) |

If a number fails, or after the recount in any case, the reviewed code is read. Each step where it
differs takes its convention, and is listed with the numbers before and after.

## Run

`scripts/t967_recount.py` writes recount.csv, `scripts/t967_checks.py` writes checks.csv.
Python 3.10 standard library, `-I -B`, one process at below-normal priority. Two runs must be
byte-identical.
