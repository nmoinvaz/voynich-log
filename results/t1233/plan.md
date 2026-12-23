# T1233 plan: replay T801 on its own committed scripts

Issue #836. The verdict rule is the issue's and is not changed here.

**Scope.** The whole of T801, no subset. T801 is one code audit on one process, seconds long. No score, gate or solver is run.

**Timed step** (no result printed): `scripts/t1233_time.py` imports the audit's modules in 0.15 s and runs one loader in 0.03 s on the macmini. The full run is expected to take under 10 s.

## Command

`scripts/t801_audit.py` runs unchanged. No wrapper or patched copy of it. From `~/Source/voynich-research`, with `W` the worktree root:

```sh
nice -n 10 python3.14 -I -B -u $W/scripts/t801_audit.py . ~/Source/voynich-log/dl/bible $W/scripts ~/Source/voynich-log/dl $W/results/t1233/replay > $W/results/t1233/replay/run.log
```

These are the arguments in `results/t801/README.md` ("Reproduce"), with the sprite's paths replaced. The script takes no seed. It stubs numpy itself, so plain `python3.14` is used.

Then, from `W`:

```sh
python3.14 -I -B scripts/t1233_compare.py ~/Source/voynich-research
```

## Inputs

| Input | State |
|---|---|
| `voynich-research` checkout | 816e49d |
| `voynich_20261028/data/IT2a-n.txt`, same as `dl/ivtff/IT2a-n.txt` | sha256 7f27a8b0…36fb5 |
| `voynich_20261028/data/ZL3b-n.txt` | sha256 bf5b6d4a…cafc |
| `results/t794/lines.csv` (commit 10c04fdb) | sha256 e7611b64…9340 |
| Python | 3.14.10 |
| solver | not called by T801, not built; last solver commit 73d38a1c |

## What is compared

1. `items.csv` and `line_diffs.csv`: byte for byte.
2. `audit.json` and `run.log`: byte for byte after replacing the data folder path. `identity.data_path` is absolute, so it differs by host.
3. Every number in `results/t801/README.md` and in the F903 row, each against the replayed output. Numbers the audit does not print (the P-line total, the logged values in other tasks' files, the 89 pairs, the 1.37 effect size) are recomputed from the source files.

All numbers are decisive. None is a drift rho or p: the audit computes no drift, so Python's hash seed should not move any value.

**Out of scope.** The file:line code citations in T801's README are read claims, not run outputs. The compare script does not check them.
