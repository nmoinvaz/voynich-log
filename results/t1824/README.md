# T1824 structure citation check

**Build passed. The checker flagged 26 citations to 17 distinct findings
for review.** Each cited row points to a later correction or replacement.
The [report](structure.txt) gives one-based line and column numbers and
all direct targets for each occurrence. No input changed.

## Main at d844f075

| Check | References checked | Hits |
|---|---:|---:|
| Missing task IDs | 1,190 | 0 |
| Missing finding IDs | 692 | 0 |
| Wrong owner in a parenthesized pair | 42 | 0 |
| Later correction or replacement | 692 | 26 |
| Task status and result context | 1,190 | 0 |

All three mentions of unfinished tasks describe status or plans. Line 273 says
T341 was dropped. Line 432 lists T537 as next work. Line 527 says it is
blocked. All three count toward existence checks.

The [plan](plan.md) defines the citation rules. A task suffix refers to
its numeric parent. The ownership check covers a single comma-separated
pair in parentheses, including a pair split across lines. Range endpoints
count only where written.

Correction links are wording checks. A flag can concern just one method,
as with F463 and F466. It does not establish that the summary is wrong.
The checker skips ordinary references, task-only pointers, and changes
that require interpreting a finding's prose. It does not follow chains.

## Reproduce

Set `PY` to the interpreter and run from the checkout root. Both passes
gave byte-identical output and exits. Exit 1 reports hits. Exit 2 means
the check could not complete.

| Command | First exit | Second exit |
|---|---:|---:|
| `nice -n 10 "$PY" -B scripts/t1824_controls.py` | 0 | 0 |
| `nice -n 10 "$PY" -B scripts/check_structure.py` | 1 | 1 |

The [positive control](controls.txt) ran before checking main. It caught
every planted error at the expected location. No manuscript score applies.

| Fixture | Hits | Checker exit |
|---|---:|---:|
| Missing task, missing finding, wrong owner, correction, unfinished result | 5 | 1 |
| Grouped corrections, replacements and wrapped pair | 4 | 1 |
| Correction after a task and replacement method | 2 | 1 |
| Explicit targets and a reference to another row | 2 | 1 |
| Valid references, ordinary links and planned work | 0 | 0 |
| Missing status column | No report | 2 |
