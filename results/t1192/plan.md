# T1192 plan: replay of T813

[Issue 795](https://github.com/nmoinvaz/voynich-log/issues/795). Written before any replay run. Base: origin/main
b6f74bc1. Runner voynich-macmini-i226-me.

## Commands

From the worktree root, one process at nice -n 10:

```sh
scripts/t1192_run.sh WORK ~/Source/voynich-log/dl
```

T813's scripts write beside themselves (`results/t813/`). The runner copies `t790_phrase.py`, `t813_variants.py`,
`t813_report.py` and `results/t790/` unchanged into the scratch tree WORK and runs them there, so no script is
patched and `results/t813/` is never written. Inside WORK, with `DATA` the download cache:

```sh
for v in V0 V1 V2 V3 V4
do
    python3.14 -I -B scripts/t813_variants.py DATA gate $v
    python3.14 -I -B scripts/t813_variants.py DATA score $v
done
python3.14 -I -B scripts/t813_variants.py DATA verify V0 V1 V2 V3 V4
python3.14 -I -B scripts/t813_report.py
python3.14 -I -B scripts/t813_variants.py DATA --mutate=gap    # must fail
```

The outputs are then copied to `results/t1192/replay/`. These are the commands of `results/t813/README.md`, with
python3.14 for python3. Seed 790 is set inside `t790_phrase.py`. No numpy, no solver (last solver commit on
origin/main: 73d38a1c, not built).

## Time and scope

One step, the ZL3b pooled gate, took 1.2 s; its values were not printed. The full run is expected to take under
5 minutes. Full replay, no subset. Cap: 1800 s.

## Inputs

ZL3b-n, IT2a-n, `bible/Latin.xml` and the Pliny XML in DATA have the sha256 recorded in
`results/t813/V1/inputs.csv`. Variant texts exist only in temporary folders; their digests go to
`results/t1192/replay/texts.sha256`.

## Comparison and decisive numbers

* Byte for byte: every JSON file, `inputs.csv`, `plan.md` and `plan.sha256` under `results/t813/V0..V4/`, and
  `cells.csv`, `calls.csv`, `controls.csv` and `tables.md`.
* Every number in F900 and in `results/t813/README.md`, rebuilt from the replayed files.
* Decisive: X, bar, gate detections, control X and bar, window counts and the call, per variant, reading and cell.
* T813 computes no drift rho or p and does not import `t156_161.py`.
