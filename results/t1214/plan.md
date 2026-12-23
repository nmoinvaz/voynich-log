# T1214 plan: replay T739 on its own committed scripts

Written before any replay output. The rule is the one on issue #817.

## Inputs

- Ledger: origin/main at 7b138f58. No script that T739 runs or imports, and no `results/t736/gate_*.json`, has changed since T739's results commit 2a46c843.
- `dl/ivtff`: ZL3b-n.txt bf5b6d4a, IT2a-n.txt 7f27a8b0, GC2a-n.txt b09570cb (sha256). Bibles from `dl/bible`.
- voynich-research at 816e49d (run directory, repo argument `.`).
- Solver: no T739 script calls it. `solver/` was built from 73d38a1c anyway; `VOYNICH_APPROX` unset.

## Commands

`scripts/t1214_run.sh` is `scripts/t739_run.sh` with these changes, and only these:

1. The output folder is its first argument, and scripts come from this worktree.
2. `python -I -B` replaces `PYTHONHASHSEED=0 python -P -s -B`. The hash seed is therefore random; if any file differs, the phase is rerun with the original flags.
3. The done file records the exit code and seconds.

```bash
O=results/t1214/replay   # absolute path when run
scripts/t1214_run.sh $O fixture
scripts/t1214_run.sh $O sweep 0 & scripts/t1214_run.sh $O sweep 1; wait
scripts/t1214_run.sh $O sweep 2 & scripts/t1214_run.sh $O sweep 3; wait
scripts/t1214_run.sh $O real
scripts/t1214_run.sh $O regate
cp results/t739/notes.md $O/   # hand-written input that report appends
scripts/t1214_run.sh $O report
uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -I -B scripts/t739_graph.py $O
```

## Run time and scope

Timed into a scratch folder, output not read: `fixture` under 1 s, `real` (one unit, 452 pairs) 2 s. The replay has 35 units, so about 1 to 2 minutes. No subset: everything is replayed.

## What is compared

- Byte for byte: every file in results/t739 except plan.md and the copied notes.md. The graph footnote holds machine specs, so a difference there alone is not decisive.
- Every number in F829 and T739's tasks.csv row, recomputed from the replayed JSON.
- T739 computes no drift rho or p. `t156_161` is imported along the chain but none of its `js()` values reach these outputs.
