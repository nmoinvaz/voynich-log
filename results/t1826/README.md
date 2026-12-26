# T1826 issue consistency

**Build passed. The live check found 421 mismatches.** Both live passes
gave byte-identical [reports](issues.txt) and exits. The positive
control caught all six planted mismatches before the live check.
The checker left the ledger and issues unchanged. No manuscript score
applies.

## Live results

Compared 1,826 tasks at d0a6ee05 with 1,432 issues from nmoinvaz/voynich-log.
The [plan](plan.md) counts one hit for each missing or multiply matched
task and one per issue for each other failed check.

| Check | Hits |
|---|---:|
| Task without an issue | 404 |
| Task with several issues | 1 |
| Open issue for done, dropped or superseded work | 0 |
| Closed issue for open or running work | 0 |
| Running label on a task whose status differs | 16 |
| Leading task ID absent from the ledger | 0 |
| Total | 421 |

Of the missing matches, 333 precede T336. Eight issue titles lack a
standalone leading ID. These include #24 and #25, which start with
T381a and T381b. The exact ID rule leaves T381 unmatched. T440 matches
#57, #58 and #64. The running labels cover 13 done tasks and three
open tasks. The report checks ledger agreement only.

## Reproduce

Set `PY` to the interpreter. Run from the checkout with tasks.csv at
d0a6ee05. The live command reads all pages and excludes pull requests.
The queue can change between requests.

| Command | First exit | Second exit |
|---|---:|---:|
| `nice -n 10 "$PY" -B scripts/t1826_controls.py` | 0 | 0 |
| `nice -n 10 "$PY" -B scripts/check_issues.py` | 1 | 1 |

An independent issue listing reproduced the same report. Its compact
[snapshot](snapshot.json) retains issue numbers, leading task tokens,
states and running labels. Other titles are blank. The replay below
also exited 1 with byte-identical output.

```sh
nice -n 10 "$PY" -B scripts/check_issues.py --issues results/t1826/snapshot.json
```

The [controls](controls.txt) compare exact diagnostics, totals and
exit codes. The saved fixtures stayed unchanged.

| Fixture | Outcome | Checker exit |
|---|---|---:|
| One mismatch of each kind | All six detected | 1 |
| Duplicate with overlapping failures | All five detected | 1 |
| Clean states, ignored titles and pull request | No hits | 0 |
| Duplicate issue number | No report | 2 |
| Missing issue fields | No report | 2 |
| Request failure | No report | 2 |
