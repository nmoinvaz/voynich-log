# T1823 run branch report

**Pass.** The positive control marked the merged run deletable. All
[fixture decisions](controls.txt) passed before the origin report. Two
runs against the [same refs](refs.txt) produced byte-identical controls,
[branch rows](branches.csv), [totals](totals.txt) and exit codes. The
report changed no branches or working files. No manuscript score applies.

## Origin at main 8891772f

Each run appears once. The groups below are mutually exclusive.

| Decision | Branches |
|---|---:|
| Deletable, task done and changes covered | 528 |
| Keep, current files match but intermediate changes are missing | 456 |
| Keep, a tip version never appeared on main | 66 |
| Keep, all tip versions reached main but main later edited a file | 11 |
| Total | 1,061 |

Keep 533 branches. All 11 unfinished runs fall in the missing tip
version group. No branch qualified through a later removal. Every name
and tip matched the snapshot. A separate listing of the main tree
confirmed the current file matches.

## Reading the report

A flag of 1 means yes. The date uses the tip committer's UTC date.
The task status comes from tasks.csv at the saved main commit.
`ancestor` tests commit ancestry. `all_reached_main` tests whether each
net file version appeared on main's first-parent line since the base.
`all_match_now` compares those paths with the saved main tip.
`later_removed` counts matching versions subsequently deleted.

`missing_commits` counts commits outside main with at least one change
whose exact resulting path, mode and object never appeared on that line.
A copied final result can omit earlier drafts. For example, T1399 has
matching final files but three commits with missing versions. The report
keeps these runs for review. See the [decision rule](plan.md).

| Comparison scope | Branches | Base |
|---|---:|---|
| fork | 1,060 | Latest shared commit on main's first-parent line |
| tip | 1 | First parent of the run tip itself |

The tip case is T336. Its original fork cannot be inferred from a
fast-forward. Only its tip commit is compared. The report describes a
snapshot, including T1823 at its plan commit. Refresh the report before
acting on any branch whose tip, main or task status may have moved.

## Reproduce

From the checkout root, set `PY` to the interpreter. The saved refs
require their commit and tree objects and main's tasks.csv locally.
Each command exited 0 on both passes.

```sh
nice -n 10 "$PY" -B scripts/t1823_controls.py
nice -n 10 "$PY" -B scripts/branch_report.py --refs results/t1823/refs.txt
```

Omit `--refs` for a live origin listing. Refresh local history first.
The report writes CSV to standard output and totals to standard error.
Exit 2 means the inputs could not be verified. Neither mode pushes or
deletes branches.
