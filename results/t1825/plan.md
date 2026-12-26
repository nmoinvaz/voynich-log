# T1825 shared push check

## Decision rule

Keep the single-worktree install and refusal on repeat by default.
With `--all-worktrees`, install a copy of the check in the repository's
common directory. Run that copy for each worktree, regardless of its
branch contents. Allow the shared install to upgrade an unchanged
T1822 hook or refresh its own hook. Refuse foreign or modified hooks
and leave adjacent hooks alone. Stop if the shared location or hook
ownership cannot be established.

## Controls

Use a temporary repository, a local destination and three worktrees.
Give the main checkout the current checker, one linked checkout no
checker and the other a permissive older copy. Exercise actual pushes.

| Control | Expected result |
|---|---|
| Positive control | Reject a planted home path and name its commit, file and line |
| Each worktree with a clean commit | Accept and report the check |
| Each worktree with a planted home path | Reject and leave the destination unchanged |
| Default installation | Check only the selected worktree and refuse a repeat |
| Upgrade and shared reinstall | Succeed from different worktrees |
| Foreign or modified pre-push hook | Refuse and preserve its bytes |
| Adjacent hook | Preserve its bytes |

Report the positive control first. Run the controls twice and compare
the reports and exit codes byte for byte. Pass only if every expectation
holds. Abstain if the fixtures or pushes cannot run. This build check
has no manuscript score.
