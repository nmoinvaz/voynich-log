# T1161 plan · replay of T623 (#764)

Written before any replay run. The rule is the one in #764.

## Inputs

| File (under ~/Source/voynich-research) | sha256 |
|---|---|
| voynich_20261028/data/ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| voynich_20261028/data/IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |

Their last commit there is 816e49d (2026-12-16), before T623 ran.

Scripts: `t623_labels.py`, `t385_common.py`, `t385_b_jars.py` and `vx.py`, none changed
since T623's commit 0cd4948e. The old scripts run unchanged and without a patch.
The solver is not called. Its last commit is 73d38a1c. `VOYNICH_APPROX` stays unset.

## Commands

From the worktree, Python 3.14.10, one process at a time:

```sh
A="$HOME/Source/voynich-research $HOME/Source/voynich-log/dl/bible scripts $HOME/Source/voynich-log/dl"
R=results/t1161/replay
nice -n 10 python3.14 -I -B scripts/t623_labels.py $=A > $R/t623.md       2> $R/t623.stderr
nice -n 10 python3.14 -I -B scripts/t623_labels.py $=A > $R/t623.rerun.md 2> $R/t623.rerun.stderr
nice -n 10 python3.14 -I -B scripts/t623_labels.py $=A --mutate=no-plant > $R/mutate.stdout 2> $R/mutate.stderr
```

The arguments are those in `results/t623/README.md`. Expected exit codes are 0, 0 and 1.
The third run must halt at the planted-difference control.

## Run time

`scripts/t1161_time.py` ran only the synthetic controls with their output hidden: 0.1 s.
A full run adds 200 paragraph samples per reading and 10 groups of 4,999 draws.
Expected under 1 minute per run, so the whole scope is replayed with no subset.

## What is compared

Decisive, all exact at the printed precision:

- `cmp` of the replayed `t623.md` with `results/t623/t623.md`, and every number in it.
- The pharmacy table in `results/t623/README.md`.
- Every number quoted in F696.
- The verdict line.
- The `--mutate=no-plant` run halts, and a fresh process repeats all rows.

The script computes no `js()` drift and draws from seeded generators over sorted or
file-ordered lists, so no number here should move with the hash seed.

Not decisive: the constants in the old `plan.md` (checked against the code only), and
the README's remarks on the T385bx table and issue #35, which T623's script does not
compute.
