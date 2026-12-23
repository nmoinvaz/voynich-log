# T1191 · Replay of T809

[Issue 794](https://github.com/nmoinvaz/voynich-log/issues/794). The rule is the issue's. This file
is committed before any run.

## Setup

- Worktree of origin/main at 1ae63034, branch `runs/i794-t1191`.
- T809 scripts, unchanged since d448a9a6: `t809_slots.py`, `t809_audit.py`, `t809_independent.py`,
  `t809_map.py`.
- Data: `~/Source/voynich-research` at 816e49d, `voynich_20261028/data/{ZL3b,IT2a}-n.txt`. Both
  sha256 digests equal `results/t809/sources.csv`.
- python3.14.10 `-I -B`, one process at a time, `nice -n 10`, BLAS thread limits as in T809's README.
- No script calls the solver, so it is not built. `git log -1 --format=%h -- solver` is 73d38a1c.
- No script uses `t156_161.py`, drift or random draws.

## Commands

`scripts/t1191_run.sh SCRATCH` runs these, with `OUT=results/t1191/replay`:

```sh
python3.14 -I -B scripts/t809_independent.py "$REPO" > "$OUT/independent.csv"
python3.14 -I -B scripts/t809_audit.py "$REPO" "$OUT" "$OUT/independent.csv"
python3.14 -I -B "$SCRATCH/frozen/scripts/t809_map.py" "$OUT"
python3.14 -I -B scripts/t809_audit.py "$REPO" "$SCRATCH/mutant" "$OUT/independent.csv" --mutate=barrier
python3.14 -I -B scripts/t809_independent.py "$REPO" --mutate=gap
python3.14 -I -B scripts/t809_map.py "$OUT/current_map"
```

`$SCRATCH/frozen` is `git archive c20baecf` of `scripts`, `results/t763`, `results/t792`,
`tasks.csv` and `findings.csv`, plus the unchanged `t809_*.py`. T809's README says to run at the
audit commit with the frozen ledgers and producer sources. `t809_map.py` reads the ledger and every
script beside it, so this is its path fix. No script is patched.

The two mutation runs must exit nonzero.

## Run time

One small step (load ZL3b, five unit kinds) took 0.09 s CPU. The full replay has a few hundred
such units per reading, so it should take under 5 minutes. No subset.

## What decides

- The 11 CSVs in `results/t809` must be byte-identical to the replay.
- Every number in T809's README, F902 and T809's row must match the replayed files.
- `map_current` runs the same map on today's ledger. It is reported beside and does not decide:
  findings and scripts added after c20baecf change its inventory by construction.
- Files over 100 kB are not committed. Their digests go to `results/t1191/replay/texts.sha256`.
