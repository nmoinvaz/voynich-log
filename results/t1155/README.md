# T1155: replay of T550

**supported.** Every number in `results/t550/` and every checkable number in row F634 reproduces exactly. All
49 generated texts and their 49 layouts are byte-identical to the originals. The logged "control-failed" stands.

Issue #758. Plan: `plan.md`. Full scope, no subset. Generated texts only.

## Compared numbers

| Number | Logged | Replayed | Match |
|---|---|---|---|
| s 2, f .08 vs T535 B seed 610, lines and layout | byte-identical | byte-identical | yes |
| Reader on that text | 99.30% | 99.30% | yes |
| Hidden setting: made at | s 3, f .15, seed 521 | s 3, f .15, seed 521 | yes |
| Hidden setting: fitted as | s 2.5, f .15 (fail) | s 2.5, f .15 (fail) | yes |
| Cards, s 2 | 44 4 1 1 1 1 | 44 4 1 1 1 1 | yes |
| Cards, s 2.5 | 46 2 1 1 1 1 | 46 2 1 1 1 1 | yes |
| Cards, s 3 and s 3.5 | 47 1 1 1 1 1 | 47 1 1 1 1 1 | yes |
| First table's share, s 2 to 3.5 | 84.6% to 90.4% | 84.6% to 90.4% | yes |
| s 3 / s 3.5 text pairs byte-identical | 12 of 12 | 12 of 12 (layouts too) | yes |
| Types per 10k, f .06 | 3,001-3,076 | 3,001-3,076 | yes |
| Types per 10k, f .1 | 3,342-3,403 | 3,342-3,403 | yes |
| Types per 10k, f .15 | 3,737-3,785 | 3,737-3,785 | yes |
| Types per 10k, f .2 | 4,159-4,213 | 4,159-4,213 | yes |
| Types spread over deck at fixed f | 2.5% or less | 1.28% to 2.50% | yes |
| Types, f .06 to .2 | +35% to +40% | +35.2% to +39.8% | yes |
| Singletons, f .06 to .2 | 64% to 76% | 63.7-63.9% to 76.3-76.5% | yes |
| Split share over cells | near 23-27% | 22.8% to 27.0% | yes |
| h2 chars over cells | 2.234-2.329 | 2.234-2.329 | yes |
| Reader, lowest | >= 99.39% | 99.39% | yes |
| `controls.json`, `controls.md`, `recover.json`, `t550.svg` | | byte-identical | yes |
| `grid.json`, 1,296 values without `seconds` | | equal | yes |
| `hidden.json`, 27 values without `seconds` | | equal | yes |
| `t550.md`, generated part | | equal | yes |
| `run.log`, 70 lines without times and counts | | equal | yes |
| Grid and hidden texts and layouts, 98 files | commit 6b9743d | byte-identical | yes |

Drift rho and p are inside `grid.json` and `t550.md` and also match. They are not decisive.

## Commands

| Command | Exit | Time |
|---|---:|---:|
| `sh scripts/t1155_run.sh SCRATCH`, all stages | 0 | |
| - `t550_budget.py ... controls` | 0 | 6 s |
| - `t550_budget.py ... grid` | 0 | 751 s |
| - `t550_budget.py ... recover` (control-failed, as logged) | 1 | 14 s |
| - `t550_report.py results/t1155/replay` | 0 | 0 s |
| `PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B scripts/t1155_compare.py` | 0 | |

- No script is patched. `scripts/t1155_one_worker.py` cuts the pool from two workers to one.
- Python 3.14.7, no third-party packages. The old run did not record its version.
- The `verdict` stage was not run by T550 and is not replayed.
- Texts are over 100 kB and not committed: hashes are in `replay/texts.sha256`.

## Notes

- `t550.md` differs from the old file only by its last section, "Why the control failed", which was added by
  hand. `t550_report.py` does not write it. Its numbers are in the table above.
- `grid.json` and `hidden.json` differ as bytes only in the `seconds` timing fields.
- The comparison script was fixed twice after the replay, before this verdict: it crashed importing the old
  scripts without arguments, and its first `run.log` check kept the two-worker progress counts and the controls
  lines the wrapper adds to the log. No replayed file changed.
- F634 ends "joins at these rates close neither the type gap nor the split gap". T550 compared nothing with the
  Voynich, as the same row says, and no T550 output holds either gap. This replay does not check that clause.
- F634's "which also limits T515's grid" is an inference and was not tested.
