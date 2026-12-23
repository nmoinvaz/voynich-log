# T1226 plan: replay T769 (issue #829)

Fixed before any replay output.

## Scope

Full replay. No subset: the old runs took about two minutes of one process (done.*.txt), and the fixture here takes 0.4 s.

## Commands

`bash scripts/t1226_replay.sh`, under `nice -n 10` and a 30 minute cap. It calls, in order:

* `t1226_t769_run.sh fixture`, then `fixture --mutate=` cut, cuts, plantflat, sign, space, nolen, words (each mutant must fail)
* `repro`, `count`
* `gate ZL3b`, `gate IT2a`, `score ZL3b`, `score IT2a`, `report`
* `t1226_t769_graph.py`

Seeds are the scripts' own (769, `PYTHONHASHSEED=0`). Python 3.14 with numpy, flags `-P -s -B` as in the old wrapper. One thread. No solver, no pool.

## Path changes

* `scripts/t1226_t769_run.sh`: copy of `t769_run.sh` with scripts dir set to this worktree and output to `results/t1226/replay`.
* `scripts/t1226_t769_graph.py`: copy of `t769_graph.py` with output dir `results/t1226/replay`.
* Home paths in replayed logs are rewritten to `~` before commit.

## Inputs

Research checkout 816e49d8, ledger 4853f523, solver 73d38a1c (unused). Old scripts, their imports and results/t769 are unchanged since a0fe2f16.

## Rule

Supported if every number in results/t769 and F861 reproduces. Refuted if a decisive number differs. Undecided if a script cannot run. No drift statistic is involved.
