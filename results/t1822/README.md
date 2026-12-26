# T1822 pre-push check

**Pass.** Each of the ten planted commits was refused with the correct
commit, file, line and reason. The positive control passed before the
history scan. Fixture reports and history reports each matched byte for
byte across both runs. No manuscript score applies.

| Control | Result | Exit |
|---|---|---:|
| Clean root and portable paths `~/` and `<scratch>` | Accepted | 0 |
| Home paths for both Unix layouts and the Windows layout | Each identified on line 2 | 1 |
| Private temporary directory, per-user folders and named temporary prefix | Each identified on line 2 | 1 |
| Nested `target`, `__pycache__` and `dl` folders | Each identified on line 1 | 1 |
| File of 50,000,001 bytes | Refused | 1 |
| File of 50,000,000 bytes | Accepted | 0 |
| Added path removed in the next commit | First commit identified | 1 |
| Pushes to new and existing branches | Both stopped at the intermediate leak | 1 |
| Overlapping updates with a deletion | All ten findings listed once | 1 |
| Deletion alone, unchanged and removed text | Accepted | 0 |
| Separate hunks, type change and move into target | Correct paths and lines | 1 |
| Invalid hook input or unknown revision with `--report` | Stopped | 2 |
| Install into a custom hooks directory | Adjacent hook preserved | 0 |
| Repeat install | Existing check preserved | 1 |
| Clean push and sibling worktree push | Accepted | 0 |

## History

The last 200 commits through 8891772f produced two findings. Both are
examples in the rule filing T1822 itself. The check reports a category
once per added line. It makes no exception for the ledger.

| Commit | Location | Reason |
|---|---|---|
| 5a352f3b629c | tasks.csv:1823 | Home path |
| 5a352f3b629c | tasks.csv:1823 | Temporary path |

## Use

Set `PY` to the interpreter. Run from the checkout root. Installation
is optional and copies the checker into the active hooks directory.
An existing pre-push hook blocks installation, including a shared one.
Only the selected worktree path runs the copy. Moving the checkout or
updating the checker requires replacing the installed copy.

```sh
nice -n 10 "$PY" -B scripts/check_push.py origin/main..HEAD
nice -n 10 scripts/install_push_check.sh .
```

Without a range, supply pre-push records on standard input. Updates use
the supplied old and new tips. New branches exclude local tracking refs
for the destination, defaulting to origin. Refresh them before pushing
if they are stale. A missing tracking ref can cause extra history to be
checked. A stale one can exclude history. Merge patches use the first
parent. Binary files get directory and size checks. File findings use
line 1. Text findings use the added line number.

## Reproduce

Set `PY` and `PY39` to the interpreters below. Use a fresh scratch
directory. The fixtures need an existing commit identity and push only
to a disposable local repository.

```sh
d='<scratch>'
nice -n 10 "$PY" -B scripts/t1822_check.py > "$d/checks1"
nice -n 10 "$PY39" -B scripts/t1822_check.py > "$d/checks2"
nice -n 10 cmp "$d/checks1" "$d/checks2"
nice -n 10 "$PY" -B scripts/check_push.py --report 8891772f~200..8891772f > "$d/report1"
nice -n 10 "$PY39" -B scripts/check_push.py --report 8891772f~200..8891772f > "$d/report2"
nice -n 10 cmp "$d/report1" "$d/report2"
```

| Run | Fixture exit | History exit |
|---|---:|---:|
| 3.14.3 | 0 | 0 |
| 3.9.6 | 0 | 0 |
| Byte comparison | 0 | 0 |
