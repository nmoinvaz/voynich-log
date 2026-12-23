# T1196 · Replay of T899

[Issue 799](https://github.com/nmoinvaz/voynich-log/issues/799). The rule is the issue's.

## Inputs

| Input | State |
|---|---|
| T899 scripts and every module they import | unchanged since T899's results commit 1ef9c9db |
| ZL3b-n.txt | sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| IT2a-n.txt | sha256 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |
| Python | 3.14.10, numpy 2.5.5 through uv |
| Solver | 73d38a1c; not called by these scripts, not built |
| Seed | Random(899), set in t899_gate.py |

## Commands

From the worktree root, `bash scripts/t1196_run.sh`. It runs, at nice 10, one process at a
time, with `python -I -B` and the thread limits of T899's README:

| Step | Command | Writes |
|---|---|---|
| gate | `t1196_run.py gate results/t1196/replay ARGS` | margins, gate, trials |
| score | `t1196_run.py score results/t1196/replay ARGS` | coverage, agreement, score, decision |
| gate_verify_old | `t899_gate.py ARGS --verify` | nothing; compares with results/t899 |
| score_verify_old | `t899_score.py ARGS --verify` | nothing; compares with results/t899 |
| mutate_index | `t1196_run.py gate <temp folder> ARGS --mutate=index` | nothing; must fail |

`ARGS` is `~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts
~/Source/voynich-log/dl`.

`scripts/t1196_run.py` imports the unchanged T899 modules and only moves their output folder,
which T899 fixes to results/t899. No old script is patched.

## Time and scope

Importing the modules, running the toy and fixture checks and parsing both files took 0.33 s.
The full replay is expected to take under 1 minute, so nothing is left out.

## Comparison

Every cell of the seven CSVs, cmp of each file, and every number quoted by F988 and T899's
README. All are decisive. T899 computes no drift value, so the hash seed note does not apply.
