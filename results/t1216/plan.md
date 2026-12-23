# T1216 plan: replay of T743

Full replay, no subset. Base: origin/main at c82b44d0.

## Commands

    scripts/t1216_run.sh /private/tmp/claude-501/t1216_tree

The wrapper copies the committed `scripts/`, the input result folders (t662 to t739), `results/t743/notes.md` and
`findings.csv` into a new scratch tree. It then runs there, unchanged and one after another:

1. `python -I -B t743_units.py` (rebuilds units.json and units.md)
2. `t743_run.sh fixture`, `hand2`, `regate`, then `task` for t707, t668, t701, t712, t708, t724, t726, t705, t721, t737, t662, t730
   (seed 743 and T739's seeds, PYTHONHASHSEED=0, nice 10)
3. `python -s -B t743_report.py` (t743.md, calls.json, t743.svg)

The copy is needed because the scripts write to `results/t743/` beside themselves. `t743_run.sh all` is not used:
it starts four processes at once. No script is edited.

## Expected run time

Fixture step: 0.75 s. The original log shows 109 s wall for all phases four at a time, so under 15 minutes of one
process on a loaded machine. Cap: 60 minutes.

## Compared

Every file in results/t743/ byte for byte, and every number in t743.md and in findings row F847.
No script imports t156_161.py drift, and T743 reports no drift rho or p. No solver.

## Correction after the first launch

The first scratch tree held only the result folders named in T743's scripts. Imported modules also read other folders
(`results/t442`), so `hand2`, `regate` and `task t707` stopped with FileNotFoundError. That launch was stopped and no
number from it is used. The wrapper now clones the whole committed tree without `results/t743` (notes.md excepted) and
stops at the first failing phase. It runs in `/private/tmp/claude-501/t1216_tree2`.
