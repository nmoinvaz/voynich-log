# T1206 plan: replay T657 on its own scripts

Written before any run of T657's parts. Rule: issue #809, unchanged.

## What is replayed

T657 ran three parts of `scripts/t657_rate.py`: `controls`, `diagnose`, `counts`. Its `step1` part
never ran, because a control failed, so it is not run here either. The nine scripts the run loads
(`t657_rate`, `t130_133`, `vx`, `datatypes_screen`, `repeat_screen`, `slot_types`, `song_check`,
`chord_order`, `neume_test`) and `results/t657/` are unchanged since e7a69cf5. The replay runs in
full; no subset.

## Commands

    scripts/t1206_run.sh DL

The wrapper copies `results/t657/t458_stored.json` (an input the script reads from its output folder)
into `results/t1206/replay/`, changes to `~/Source/voynich-research`, and for PART in `controls`,
`diagnose`, `counts` runs:

    nice -n 10 uv run -q --no-project --with numpy python -I -B WT/scripts/t657_rate.py \
        . ~/Source/voynich-log/dl/bible WT/scripts DL WT/results/t1206/replay PART

One process at a time. No script is patched.

The only path change: T657 read `dl/t458_currier_signatures/repo/RF1b-e.txt`, which is no longer in
the ledger's `dl/`. `DL` is a scratch folder holding a fresh clone of
https://github.com/labyrinthinesecurity/currier-signatures at 5d50101 (no license, so not committed).

## Inputs checked

| File | SHA-256 | Recorded before |
|---|---|---|
| Parisel `RF1b-e.txt` | 4f8f096e...4c63 | `results/t458/sources.md` at 8d5e781, equal |
| `ZL3b-n.txt` (voynich-research) | bf5b6d4a...cafc | earlier sources tables, equal |
| `Latin.xml` | 5bba9f75...df31 | earlier sources tables, equal |
| `Italian.xml` | b0b16b82...e752 | earlier sources tables, equal |
| `German.xml` | 49be6f5e...52a3 | earlier sources tables, equal |

`t458_stored.json` will be compared with `results/t458/signatures.json` at 8d5e781.

## Run time

Loading the three Bibles and one `sizes()` call on Latin took 0.5 s (nothing written). `controls`
makes under 20 such calls. T657 reports 9 s for it. All three parts: under 1 minute.

## Comparison

- `controls.json`, `c2_diagnosis.json`, `samples.json`: byte for byte with `results/t657/`.
- Every number in `results/t657/t657.md` and in the F737 row, against the replayed files.
- Decisive: the verdict's numbers (C1 checks, C2's fall 12 of 12 and agreement 8 of 12, the rates,
  the class flip, the sample counts).
- Not recomputed: figures quoted from Parisel's paper (class labels carry 3% of the boundary
  information), which no T657 script produces.
- No compared value is a drift value, so the hash seed does not enter.

## Solver

No script here calls the solver. Built anyway from origin/main a2e3a41b;
`git log -1 --format=%h -- solver` = 73d38a1c. `VOYNICH_APPROX` unset.
