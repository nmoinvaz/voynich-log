# T1224 · Replay plan for T757

Written before any replayed value. Full replay, no subset.

## Code and inputs

- Worktree of origin/main at 80c051f1. T757's scripts and everything they import run unchanged.
- T757's inputs under `results/` are unchanged since its commit e6a62604.
- Research checkout `~/Source/voynich-research` at 816e49d. Data under `~/Source/voynich-log/dl`.
- Python 3.14.10, NumPy 2.5.5 from `uv run --no-project --with numpy`. T757 used a venv that is
  no longer on this machine.
- No T757 job calls the solver. Last solver commit: 73d38a1c. `VOYNICH_APPROX` is unset.
- **Path fix.** T757's README passes `dl/bible` as the Bible folder. It holds 19 XML files here,
  too few for the 79 languages in T757's t402 table. The wrapper passes `dl/bible-corpus/bibles`
  (108 XML). All 19 files are byte-identical to their copies there. T1212 found the same.

## How it runs

T757's scripts write into `results/t757/` and skip finished jobs. `scripts/t1224_run.sh setup`
extracts `scripts/` and `results/` into the untracked folder `results/t1224/tree` without T757's
outputs. It links the copy's `results/t757/full` and `shared` to `results/t1224/replay/`. No script
is patched and the committed `results/t757/` is never written.

The copy keeps T757's `control.md` and `inventory.md`. The scripts check their hashes before they
score. The replayed versions go to `replay/` and are compared there.

## Commands

`scripts/t1224_run.sh <step> results/t1224/tree results/t1224/replay`, at most two at once,
`nice -n 10`, BLAS threads 1.
`A` = `~/Source/voynich-research ~/Source/voynich-log/dl/bible-corpus/bibles scripts ~/Source/voynich-log/dl`.

```sh
# gate
python -I -B scripts/t734_joined.py $A --control       > control.md
python -I -B scripts/t757_input.py $A                  > inventory.md
python -I -B scripts/t757_coverage.py $A               > coverage.md
# full, shared (two streams)
python -I -B scripts/t757_rows.py $A full
python -I -B scripts/t757_rows.py $A shared
# after
python -I -B scripts/t757_split.py $A                  > split.md
python -I -B scripts/t757_end.py $A
python -I -B scripts/t757_end.py $A report             > ending.md
python3.14 -I -B scripts/t757_panel.py                 > panel.md
python3.14 -I -B scripts/t757_graph.py
# then every deliberate fault in T757's README table; each must exit nonzero
```

`python` is the NumPy interpreter above. Seeds and every other draw are fixed in the old code.

## Run time

One small step, timed with outputs unread: jobs t219 4.9 s and t412b 27.7 s on the full input.
T1212 ran the same panel jobs on this machine today, at 30 s for t412b and 13 minutes through its
23rd job. One panel should take about 15 minutes and the whole replay about 40 minutes of one
process. That is under 1 hour, so no subset.

## Comparison and rule

Byte comparison with `results/t757/` of `control.md`, `inventory.md`, `coverage.md`, `split.md`,
`ending.md`, `panel.md`, `end-*.json`, `t757.svg` and every committed file under `full/` and
`shared/`. Then every number in T757's README and in F855. Files over 100 kB are not committed;
`replay/texts.sha256` lists their hashes, compared against the committed copies.

Verdict as issue #827 fixes it: supported if every decisive number reproduces exactly, refuted if
one differs, undecided if a script cannot run.

Not decisive, declared now:

- T419b's no-class plant Q3. It follows Python's hash seed (T646, T1093).
  The control's pass or fail stays decisive.
- Any drift rho or p. No T757 finding rests on one.
- Run times and paths.

## Amendment: gibberish samples

Written after both row streams stopped in t402, their 25th job (`statistics.median` of an empty
list). The gate step and 24 jobs per input had finished. Of their replayed files, only the three
gate outputs had been compared, and all three matched.

This machine has no `dl/gaskell/gib`, which `t402_end_lock.py` globs. `scripts/t1224_dl.sh` builds
the untracked `results/t1224/dl`: links to every entry of `~/Source/voynich-log/dl`, plus the 38
samples from `data/gibberish_transcriptions.zip` of danielgaskell/voynich at d076a7d (sha256 as in
`results/t458/sources.md`). The wrapper now passes that folder as the fourth argument of `A`. This
is the second path fix, the same one T1212 made. The 24 finished jobs are kept and every output is
still compared byte for byte.
