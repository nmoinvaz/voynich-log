# T1816 worktree cleanup

**Pass.** The positive control selected only the finished, pushed,
clean worktree. The dry run changed nothing. The first removal pass
removed that worktree alone. The second removed nothing. Both runs
produced byte-identical reports with the scratch root shown as
`<scratch>`. No manuscript scoring applies.

| Required fixture | Result |
|---|---|
| Done, pushed and clean | Removed |
| Tracked edit | Kept with edit intact |
| Untracked file | Kept, reported `file name` and 7 bytes, withheld contents |
| Unpushed commit | Kept |
| Running task | Kept |
| Unknown task | Kept |
| Main checkout with a finished task ID | Kept |

The extra controls kept staged and hidden edits, an ignored file with
a newline in its name, a stale remote reference's local branch, and
locked, detached, conflicting and invoking worktrees. Dropped and
superseded tasks qualified through a remote descendant. The local
commit qualified only after a second remote held it.

## Use

From the checkout with the current tasks.csv, set `PY` to the interpreter.
Review the plan before opting in. Run while the worktrees are idle.

```sh
nice -n 10 "$PY" -B scripts/prune_worktrees.py
nice -n 10 "$PY" -B scripts/prune_worktrees.py --go
```

Each run queries live remote branch tips once. If no reachable remote
proves coverage using locally available history, the worktree stays.
Refresh local history if a remote tip is missing. The removal pass
rechecks the ledger, worktree record and files. These checks cannot
exclude concurrent writes. Local branches remain.

## Reproduce

Set `PY` and `PY39` to the interpreters below. Use a fresh scratch directory.
The checks create disposable clones and need an existing commit identity.

```sh
d='<scratch>'
nice -n 10 "$PY" -B scripts/t1816_check.py > "$d/run1"
nice -n 10 "$PY39" -B scripts/t1816_check.py > "$d/run2"
nice -n 10 cmp "$d/run1" "$d/run2"
```

| Check | Exit |
|---|---:|
| Fixture run on 3.14.3 | 0 |
| Fixture run on 3.9.6 | 0 |
| Byte comparison | 0 |
| Dry run and both removal passes | 0 |
| Index override and duplicate task ID, each planted separately | 1 |

A completed plan or removal pass exits 0, including ordinary keeps.
A failed inspection or removal exits 1. Invalid arguments exit 2.
