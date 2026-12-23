# T1253 plan: replay T378

Issue #856. Written and pushed before any replay run.

## Commands

From the worktree root (origin/main f756895f):

    scripts/t1253_run.sh results/t1253/replay

It runs, once per transcription (`ZL3b-n`, `IT2a-n`), with the script unchanged:

    nice -n 10 python3.14 -I -B scripts/t378_allographs.py ~/Source/voynich-research \
      ~/Source/voynich-log/dl/bible $(mktemp -d) ~/Source/voynich-log/dl \
      voynich_20261028/data/<name>.txt results/t1253/replay/t378_<name>.md > <zl|it>.log 2>&1

Then `scripts/t1253_compare.py` compares and writes the README.

One process at a time. The seed is in the script (`random.Random(378)`). No path patch is needed.

## Run time and scope

Measured: loading ZL and scoring it once takes 0.1 s, and reading the Latin words 1 s more.
A full run scores five texts per transcription, so the replay takes under 10 s. Full replay, no subset.

## Inputs (sha256)

    5bba9f75c06858a28ebe7b2fcc19cc32b3fbf587d6bc237ceac6fe7addd3df31  dl/bible/Latin.xml
    bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc  voynich_20261028/data/ZL3b-n.txt
    7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5  voynich_20261028/data/IT2a-n.txt

No script the run imports has changed since a5d08a0d, the commit that added T378.

## Decisive numbers

- Every number and both verdict lines in the two `t378_*.md` files.
- Every number F387 quotes.

`done.txt`, both logs and both `.md` files should match byte for byte.

No solver is called. T378 computes no drift. It imports `t156_161.py` indirectly but never calls
`js()`, and its sums follow insertion order, so the hash seed should not move any value.
