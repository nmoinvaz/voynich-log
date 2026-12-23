# T1223 · Replay of T756

[Issue 826](https://github.com/nmoinvaz/voynich-log/issues/826). Written before any
replay output. [T756](../t756/README.md), finding F848.

## Rule

From the issue. Supported if every decisive number reproduces exactly or files are
byte-identical. Refuted if a decisive number differs. Undecided if a script cannot run.

## Scope

The full replay. No subset: it is well under 1 hour of one process.

## Commands

From the worktree root, one process at nice 10.

```sh
bash scripts/t1223_run.sh
python3.14 -I -B scripts/t1223_compare.py
```

`t1223_run.sh` runs T756's own commands (its README) with the same arguments:

```sh
t756_section.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl gate
t756_section.py ... score
t756_section.py ... score --mutate={section,page,plant,unit,local,gate}
t756_graph.py   (as the patched copy t1223_graph.py)
```

Seeds are the script's own: bootstrap `Random(756)`, plants `Random(1756)`.

## Changes from the old commands

* Python 3.14.10 with NumPy 2.5.5 through `uv run`, in place of
  `~/Source/negative-mass/.venv`, which does not exist on this machine.
* `scripts/t1223_graph.py` is `t756_graph.py` with the output folder changed to
  `results/t1223/replay` by one sed substitution, so it cannot write over T756.
* `scripts/t1223_env.sh` holds the interpreter, thread limits and arguments.
* The score mode reads the committed `results/t756/gate.md` as its frozen gate.

## Timing

Measured with `scripts/t1223_time.py`, which prints times only: input load 1.3 s,
one planted copy 0.02 to 0.05 s, full gate about 4 s. The whole run should take
under 2 minutes.

## Compared

* `gate.md` and `tables.md`, byte for byte.
* `t756.svg`, byte for byte. Its footnote prints the host, so that line may differ
  on another machine. The graph is not decisive.
* Every number in T756's README and in F848, against the replayed files.
* Numbers T756 quotes from T755 and T749 are checked against those tasks' committed
  tables. They are not rerun.
* The six planted faults must each stop the run.

No script imports `t156_161.py` for drift, so no hash-seed drift values arise.
No script calls the solver. It was still built from this worktree per the standing
rule: solver commit 73d38a1c, `VOYNICH_APPROX` unset.

## Inputs (sha256)

| File | sha256 |
|---|---|
| dl/ivtff/CD2a-n.txt | edc18e6de699c50d575925d4f469685ccbbe22c9755b9b8a3b002f83253cbde5 |
| dl/ivtff/FG2a-n.txt | a1460a05ff610a406e62b4095a8f8e88c04653c1ef4aa5ad6428ddb1ac01fe06 |
| dl/ivtff/GC2a-n.txt | b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f |
| dl/ivtff/ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| voynich-research ZL3b-n.txt | same as dl ZL3b-n.txt |
