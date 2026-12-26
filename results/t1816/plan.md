# T1816 worktree cleanup plan

Issue #1424 is a build check. No manuscript score applies.

## Decision rule

Use the invoking checkout's tasks.csv. Always skip the main checkout.
Require a single task ID from the linked folder or branch. Its status
must be done, dropped or superseded. Require the branch tip to be
reachable from at least one remote branch. This covers its ancestors.
Require a clean index, clean tracked files and no untracked files,
including ignored files. Report paths and byte counts only for those files.

Default to a read-only plan. With `--go`, recheck before requesting
ordinary worktree removal. Never force removal or delete files directly.
Keep and explain unknown or conflicting IDs, missing remote evidence,
locked, detached or inaccessible trees and failed checks. Abstain on an
unreadable ledger or worktree list.

## Controls

Use a fresh temporary clone outside the checkout. Check the positive
control first. Verify the dry run leaves all fixtures intact.

| Fixture | Expected action with `--go` |
|---|---|
| Finished, pushed and clean | Remove |
| Tracked edit | Keep |
| Untracked file | Keep, show path and size, suppress contents |
| Local commit absent from all remotes | Keep |
| Running task | Keep |
| Unknown task | Keep |
| Main checkout | Keep |

Require a second removal pass to do nothing. Repeat from a fresh clone
and compare reports and exit codes byte for byte after replacing the
scratch root with `<scratch>`. Pass only if every expectation holds.
Abstain if the fixtures cannot be built or inspected.
