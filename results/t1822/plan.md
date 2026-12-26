# T1822 pre-push check

## Decision rule

Inspect each outgoing commit separately, including roots and intermediate
commits. Compare merges to the first parent. In hook input, ignore deletions,
use the supplied old tip for updates and exclude the destination's known
history for new branches. Combine overlapping updates without duplicate
reports. Also accept an explicit revision range.

Reject added lines containing any of the three home directory forms or
three temporary directory prefixes in issue #1430. Reject added paths
under target, __pycache__ or dl and new or changed files over 50,000,000
bytes. Count a move into a blocked directory as an addition. Report the
commit, file, new line number and reason. Use line 1 for file checks.
Never print the matching text.

| Exit | Meaning |
|---|---|
| 0 | Clean, or completed with `--report` |
| 1 | At least one violation in enforcing mode |
| 2 | Invalid input or incomplete inspection, including in report mode |

## Controls

Work in a temporary repository outside the checkout. Plant each violation
in its own commit. Require the first positive control to name the correct
commit, path, line and reason before the history check. Verify a clean
commit, both portable placeholders, the exact size boundary, a removed
leak in the middle of a range, hook input and an actual local push.
Check that installation preserves adjacent hooks and refuses an existing
pre-push hook.

Report the last 200 commits ending at 8891772f on main. Findings are
observations and must leave report mode successful. Run twice and compare
output and exit codes byte for byte. Pass only if every control agrees.
Abstain if a fixture cannot run or history cannot be read. This build
check has no manuscript score.
