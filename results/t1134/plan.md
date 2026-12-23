# T1134 plan: replay T929

Issue [#737](https://github.com/nmoinvaz/voynich-log/issues/737). The rule is fixed there.
Written before any run of T929's gate or score.

## Commands

Run from the worktree root (origin/main at a2d9e741) by `scripts/t1134_run.sh DL`, one process,
`nice -n 10`, thread variables set to 1. `PY` is
`uv run -q --no-project --with numpy==2.5.5 python -I -B` (CPython 3.14.10).
`ARGS` is `~/Source/voynich-research $DL/bible scripts $DL`.

1. `PY scripts/t929_gate.py ARGS --verify`
2. `PY scripts/t929_score.py ARGS --verify`
3. `PY scripts/t929_gate.py ARGS --mutate=join` (must exit nonzero)
4. `PY scripts/t1134_run.py gate ARGS`
5. `PY scripts/t1134_run.py score ARGS`

Steps 1 to 3 are the commands in results/t929/README.md on unchanged scripts. The two `--verify`
steps compare bytes with results/t929 and write nothing. Steps 4 and 5 import the same scripts
and only move their output folder to results/t1134/replay. No script is patched. No seed is used.
No solver is called.

## Data

`~/Source/voynich-log/dl` has no `t641_*` or `t652_*` manuscript sources. `DL` is a session
scratchpad folder: links to the entries of `dl`, plus a copy of the seven source folders that an
earlier session had fetched. All 162 hashes in results/t641/SHA256SUMS and all 202 in
results/t652/SHA256SUMS match. `voynich-research` is at 816e49d.

None of the 95 repo modules the gate imports, nor results/t641, t652 or t929, changed since
91673f21 (T929 results).

## Time

One small step, measured: imports and source manifest check 0.2 s, parsing all 3,367 blocks
1.2 s. The five steps should take under 2 minutes. The full replay is run, with no subset.

## Comparison

Every file in results/t929 except plan.md and README.md (7 CSVs) by bytes, and every number in
README.md and the F1018 row recomputed from the replayed CSVs by `scripts/t1134_compare.py`.
Supported if every decisive number reproduces.
