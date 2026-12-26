# T1817 ledger consistency

**Build passed. The ledger failed the exact file check.** The positive
control caught all seven planted errors before the main run. Both runs
produced byte-identical reports and exit codes. No ledger rows changed.

## Reproduce

Run from the repository root. The controls use a temporary local clone.
The checker reads both working CSVs and compares result paths with the
checked-out commit, even when the index contains staged changes.

| Command | First exit | Second exit | Output |
|---|---:|---:|---|
| `nice -n 10 python3 -B scripts/t1817_controls.py` | 0 | 0 | [Controls](controls.txt) |
| `nice -n 10 python3 -B scripts/check_ledger.py` | 1 | 1 | [All hits](ledger.txt) |

The control runner checks exact output and exit codes. The checker exits
0 for clean input, 1 for hits and 2 if it cannot complete the check.

| Control | Observed | Checker exit |
|---|---|---:|
| Planted errors | All 7 detected, no extras | 1 |
| Same errors with the missing result staged | Same 7 hits | 1 |
| Clean ledger | No hits | 0 |
| Two directory paths and an ID gap | Only the directories flagged | 1 |
| Missing status column | Check declined | 2 |

## Main at 6284e729

Checked 1,820 tasks and 1,896 findings. The [plan](plan.md) fixes the
status list and treats each comma-separated path as a file reference.

| Check | Hits |
|---|---:|
| Duplicate task IDs | 0 |
| Unknown statuses | 0 |
| Missing findings on done tasks | 0 |
| Duplicate finding IDs | 0 |
| Out-of-order or invalid finding IDs | 0 |
| Findings with missing tasks | 0 |
| Result paths absent from the commit | 6 |
| Result paths naming directories with tracked files | 4 |

[The report](ledger.txt) lists all ten references by record, finding ID
and path. F403, F404 and F405 name the same directory. F603 names another.
