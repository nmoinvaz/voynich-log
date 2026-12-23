# T1227 · Replay of T771

[Issue 830](https://github.com/nmoinvaz/voynich-log/issues/830). Written before any
replay output. [T771](../t771/README.md), finding F863.

## Rule

From the issue. Supported if every decisive number reproduces exactly or files are
byte-identical. Refuted if a decisive number differs. Undecided if a script cannot run.

## Scope

The full replay. No subset: it is well under 1 hour of one process.

## Commands

From the worktree root, one process at a time at nice 10.

```sh
bash scripts/t1227_run.sh
python3.14 -I -B scripts/t1227_compare.py
```

`t1227_run.sh` runs these T771 phases, each through `t1227_t771_run.sh`:

* `fixture`, then `fixture --mutate={exactonly,flip,noindel,plantswap,swap,thr15}`
* `repro`, `count`
* `gate ZL3b`, `gate IT2a`, `score ZL3b`, `score IT2a`
* `report`, then the graph

Seeds are the script's own, from 771. The score phase reads the replayed gate files.

## Changes from the old commands

* `scripts/t1227_t771_run.sh` is `t771_run.sh` with two sed substitutions. Scripts
  come from this worktree and output goes to `results/t1227/replay`. Python's
  `-P -s -B` becomes `-I -B`.
* `-I` ignores the wrapper's `PYTHONHASHSEED=0`. No number in T771 depends on set
  order: the word list and the one-edit pairs are sorted before use.
* `scripts/t1227_t771_graph.py` is `t771_graph.py` with the output folder changed.

## Timing

`scripts/t1227_time.py` prints times only. Loading ZL3b B takes 0.1 s and one
planted copy with its interval takes 0.02 s. The whole run should take under 3 minutes.

## Compared

* Every file in `results/t771`, byte for byte. The mutant logs print the script's
  path, so they are compared with that path normalized.
* `t771.svg` byte for byte. Its footnote prints the host. The graph is not decisive.
* Every number in the JSON files, leaf by leaf.
* Every number in T771's README and in F863, against the replayed files.
* Numbers quoted from T371 and T922 are checked against those tasks' committed
  results. They are not rerun.
* The six planted faults must each stop the run.

No script computes drift through `js()`, so no hash-seed drift values arise.
No script calls the solver. It was still built from this worktree per the standing
rule: solver commit 73d38a1c, `VOYNICH_APPROX` unset.

Python 3.14.10, NumPy 2.5.5.

## Inputs (sha256)

| File | sha256 |
|---|---|
| dl/ivtff/ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| dl/ivtff/IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |
