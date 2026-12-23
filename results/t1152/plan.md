# T1152: replay of T506 (issue #755)

Written before any run of the replay. The issue's rule is fixed and holds every condition.

## Commands

```sh
scripts/t1152_run.sh
```

It runs, unchanged, with W the worktree, D `~/Source/voynich-log/dl`, R `W/results/t1152/replay`:

```sh
PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B W/scripts/t506_quire_stock.py \
  ~/Source/voynich-research D/bible WORK D R/t506
nice -n 10 python3.14 -P -s -B W/scripts/t506_graph.py R
```

- `-P -s -B` with `PYTHONHASHSEED=0` is what T506's plan states. `-I` cannot be used: it ignores the variable,
  and the script asserts it.
- Arguments are the script's own `REPO BIBLES WORK DL OUTDIR`. WORK is a new temporary folder. Seeds 455-459 are in the script.
- The script reads T498's and T503's saved texts from the folders beside OUTDIR. The run script links `R/t498` and
  `R/t503` to `results/t498` and `results/t503`. The links are not committed.
- No script is patched or copied. The script's own pool has 2 workers. Standard library only.
- No solver is called, so none is built. Last solver commit on origin/main: 73d38a1c.

## Expected run time

`scripts/t1152_time.py` timed setup at 0.2 s and one walk at under 0.1 s (A and B), printing seconds only. The script does
20 walks and reads 20 saved texts, so under 1 minute. Full replay, no subset.

## What is compared

- `t506.json`, `t506.log` and `quire_types.svg` against `results/t506/`.
- `t506.md` against the old file up to the "Graph:" line. The "Graph:" and "Reading" text after it was added by hand, so
  its numbers are recomputed from the replayed `t506.json` by `scripts/t1152_compare.py`.
- The 22 poured texts (10 T467, 10 narrowing, 2 Timm), byte for byte. Each is over 100 kB, so not committed: their
  sha256 goes in `replay/texts.sha256`.
- Every number in findings row F577.

Every number above is decisive. The script computes no drift from `js()`: its rho is a Spearman rank correlation of type
counts. So the hash seed exception does not apply. A host footnote in the SVG is not a number of the finding.

## Code and inputs

The scripts T506 imports are unchanged since its commit b3114eab, except `data_graphs.py` (graph drawing only).
`results/t498`, `results/t503` and `results/t506` are unchanged since then. Python 3.14.10.

| sha256 | File (voynich-research 816e49d) |
|---|---|
| bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc | voynich_20261028/data/ZL3b-n.txt |
| 75e3bab72b7b9104d43efa048a17d53986df8f54088f9b4a2a9c9fb578c1bce2 | voynich_phase6/data/timm_generated_text.txt |
