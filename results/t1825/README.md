# T1825 shared push check

**Pass.** The positive control named the planted commit and line 2 of
`notes`. All three worktrees ran the shared checker. Each clean push
reached the local destination. Each rejected push left its branch at
the clean commit. The reports matched byte for byte.

| Worktree | Clean exit | Planted home path exit |
|---|---:|---:|
| Main with current checker | 0 | 1 |
| Linked without checker | 0 | 1 |
| Linked with a checker that accepts everything | 0 | 1 |

| Installation control | Exit | Result |
|---|---:|---|
| Original T1822 installer | 0 | Sibling skipped the hook |
| Default repeat | 1 | Original hook intact |
| Upgrade from linked worktree | 0 | Original hook replaced |
| Shared reinstall from another worktree | 0 | Still enforced |
| Default over shared | 1 | Shared hook intact |
| Fresh shared install | 0 | Same launcher and checker |
| Foreign, edited or linked hook | 1 each | Existing and adjacent hooks intact |
| Different hook directories | 1 | No partial install |
| Shared custom directory | 0 | Planted push refused with exit 1 |

## Use

Run the installer from the checkout with the desired checker version.
The argument selects a worktree of the repository to guard.

```sh
nice -n 10 scripts/install_push_check.sh --all-worktrees .
```

The launcher reads `scripts/check_push.py` from the common repository
directory. Reinstall to refresh that copy after checker updates. The
shared option can upgrade an exact single-worktree hook for a registered
checkout with the same checker source. It refuses edited hooks, relative
hook directories and different hook directories across live worktrees.
Omit the flag to keep installation local to one worktree. That mode
refuses every existing pre-push hook.

## Reproduce

Use a fresh scratch directory. Set `PY` and `PY39` to the interpreters
below and `BIN39` to the directory containing the latter. The controls
read the original installer and checker from 429a4c39. They require a
commit identity and use only disposable repositories for pushes.

```sh
d='<scratch>'
nice -n 10 "$PY" -B scripts/t1825_check.py > "$d/run1"
nice -n 10 env PATH="$BIN39:$PATH" "$PY39" -B scripts/t1825_check.py > "$d/run2"
nice -n 10 cmp "$d/run1" "$d/run2"
nice -n 10 "$PY" -B scripts/t1822_check.py
```

| Check | Exit |
|---|---:|
| Shared controls on 3.14.3 | 0 |
| Shared controls on 3.9.6 | 0 |
| Byte comparison | 0 |
| Original T1822 controls | 0 |
