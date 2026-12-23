# T1209 · Replay of T659

Issue #812. The issue holds the hypothesis and the verdict rule.

## Commands

From the root of a worktree of origin/main:

```sh
scripts/t1209_run.sh results/t1209/replay
```

The wrapper runs, one process at a time at `nice -n 10`:

```sh
D=~/Source/voynich-log/dl
uv run -q --no-project --python 3.14 --with numpy python -I -B scripts/t659_final.py \
    ~/Source/voynich-research $D/bible scripts $D            # stdout: replay/tables.md
    ... --mutate=left|join|self|plant|center                 # stdout: replay/mutate_*.txt
cmp results/t659/tables.md results/t1209/replay/tables.md
```

The arguments are those in the README's reproduction command.
Python 3.14 and NumPy from `uv` replace T659's `negative-mass` venv, which this machine lacks.
The seeds are fixed in the scripts: 653 (bootstrap), 659 (controls) and 375 (shuffles).

## Inputs

`t659_final.py` and the 88 modules it imports are unchanged since T659's results commit `ff02b2c1`.
The data match the SHA-256 values in `results/t442/sources.md`: ZL3b-n, IT2a-n and GC2a-n.
`voynich-research` is at `816e49d`.

The script does not call the solver, so nothing was built. The last solver commit is `73d38a1c`.
It computes no drift rho or p, so no value depends on the hash seed.

## Run time and scope

Imports, data reading and the self-agreement check took 0.24 s (`--mutate=self`).
The full replay is expected to take under 2 minutes. All of it runs, with no subset.

## What is compared

- `tables.md`, byte for byte.
- Every number in T659's README and in finding F738, against the replayed tables.
- The five deliberate failures: each must stop at the check the README names.
- Numbers in T659's plan are settings, not results.
