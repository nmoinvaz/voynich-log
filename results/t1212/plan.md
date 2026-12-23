# T1212 · Replay plan for T734

Written before any replayed value. Full replay, no subset.

## Code and inputs

- Worktree of origin/main at fd373aea. T734's scripts and everything they import run unchanged.
- Research checkout `~/Source/voynich-research` at 816e49d.
- Data `~/Source/voynich-log/dl` and `dl/bible` ([inputs.sha256](inputs.sha256) for the three main readings).
- Python 3.14.10. NumPy 2.5.5 from `uv run --no-project --with numpy`. T734 used a venv that
  is no longer on this machine.
- No T734 script calls the solver. The copy of the tree holds no `solver/`, so a call would fail.
  Last solver commit: 73d38a1c. `VOYNICH_APPROX` is unset.

## How it runs

`t734_rows.py` writes into `results/t734/all/` and skips any job already marked done there. So
`scripts/t1212_run.sh setup` extracts `scripts/` and `results/` into the untracked folder
`results/t1212/tree`, leaving out `results/t734/all` and `t734.svg`. It links that copy's
`results/t734/all` to `results/t1212/replay/all`. No script is patched and the committed
`results/t734/` is never written.

The other committed T734 files stay in the copy, since the scripts check against them:
`t734_joined.py` stops unless its control output equals `control.md`.

## Commands

`scripts/t1212_run.sh <stream>`, two streams at most at once, `nice -n 10`, BLAS threads 1.
`A` = `~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl`.

```sh
# setup, then in parallel:
# joined
python3.14 -I -B scripts/t734_panel.py control          > archive.md
python   -I -B scripts/t734_joined.py $A --control      > control.md
python   -I -B scripts/t734_joined.py $A                > tables.md
python   -I -B scripts/t734_joined.py $A --mutate={chain,mask,pair,edge}   # each must exit nonzero
python3.14 -I -B scripts/t734_panel.py control --mutate=archive             # must exit nonzero
# rows
python   -I -B scripts/t734_rows.py $A all              # 38 historical jobs, one at a time
# after, once both are done
python3.14 -I -B scripts/t734_panel.py all              > panel.md
python3.14 -I -B scripts/t734_panel.py all --mutate={archive,control}      # each must exit nonzero
python3.14 -I -B scripts/t734_graph.py                  # on the replayed control.md and tables.md
```

`python` is the NumPy interpreter above. Seeds (368, 368-377), the twenty page blocks and every
other draw are fixed in the old code.

## Run time

`scripts/t1212_probe.py`, printing times only: load 0.4 s, one seed of B 0.4 s. `tables` needs
about 300 such calls plus five T369 runs, under 5 minutes. T646 logged 30 minutes for the same
GC panel on a loaded machine. The whole replay should stay under 1 hour of one process.

## Comparison and rule

Byte comparison of every file under `results/t734/` that the scripts write: `archive.md`,
`control.md`, `tables.md`, `panel.md`, `t734.svg` and `all/*/*`. Then every number in T734's
README, in F833 and in the T734 task row. Files over 100 kB are not committed; their sha256 goes
in `replay/texts.sha256`, compared against the committed copy.

Verdict, as issue #815 fixes it: supported if every decisive number reproduces exactly, refuted if
one differs, undecided if a script cannot run. The graph's footnote names the host, so a
difference confined to it does not count. No T734 finding rests on a drift rho or p, so any such
value is not decisive.

## Amendment: Bible folder

Written after the `rows` stream stopped in its third job (t395) and before it restarted. `control`
had finished and `tables` was running. No replayed value had been compared.

`dl/bible` on this machine holds 19 XML files and lacks `Korean.xml`. T734's archived t402 output
lists 79 languages without final forms, so its folder held far more. The wrapper now passes
`dl/bible-corpus/bibles` (108 XML, christos-c/bible-corpus at 44e5fca) as the Bible folder, the
second argument of `A`. All 19 files in `dl/bible` are byte-identical to that copy. This is the only
path fix. The partial `rows` output went to the Trash and every job runs again.

## Amendment: gibberish samples

Written after `rows` stopped in t402 (`statistics.median` of an empty list) with 24 jobs done, and
after `tables` and the mutations had run. Of the replayed files compared by then, one line pair in
`all/t419b/t419b.md` differed; all others were byte-identical.

This machine has no `dl/gaskell/gib`, which `t402_end_lock.py` globs. `scripts/t1212_dl.sh` builds
`results/t1212/dl`: links to every entry of `~/Source/voynich-log/dl`, plus the 38 samples from
`data/gibberish_transcriptions.zip` of danielgaskell/voynich at d076a7d (sha256 as in
`results/t458/sources.md`). The wrapper now passes that folder as the fourth argument of `A`. This is
a second path fix. The 24 finished jobs are kept: each output is compared byte for byte with T734's.

## Diagnosis: t419b

`plant_none` in `t419b_paradigms.py` walks a set of strings, so its column follows Python's hash
seed. `scripts/t1212_t419b_seeds.sh` reruns that one job under seeds 0 (twice) to 9. It is not part
of the replay and changes no replayed file.
