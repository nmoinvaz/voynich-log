# T1006: replay of T632 (#609)

Full replay, no subset. T632 has one script, `scripts/t632_shares.py`, with no seed
argument of its own (it uses T611's draws, seed 611, 2,000 draws). No path fix, worker
limit or patched copy is needed. The script uses no multiprocessing pool.

Run from the worktree root, one process, nice -n 10. Outputs go to `results/t1006/`.

1. The command in T632's README, with its diff replaced by a file:

```sh
nice -n 10 python3 -I -B scripts/t632_shares.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl > results/t1006/t632.md
```

2. A second run of the same command through `uv run -q --no-project --with numpy python -I -B`,
   into `results/t1006/t632_uv.md`.
3. The deliberate failure, command 1 with `--mutate=drop`. It should exit non-zero with
   "enumerated moments differ".

## Comparison

- `cmp` of each full output against `results/t632/t632.md`.
- F708's and T632 README's numbers against the replayed tables: the 12 shares on ZL's side and
  within 8% of ZL's; later-line y 37.1% / 42.8% against 15.4% / 12.0%; y below expectation on
  first lines; first-line t 65% / 60%; later-line z y +15.6/+28.9, t +7.9/+15.0, ch -14.9/-17.1;
  T611 means within .36%; enumeration match on every line of up to 8 words.

## Expected time

Timed on one step (load ZL, 100 enumerated lines, T611's simulation): load .1 s, simulation
5 s, enumeration about 6 s per reading by extrapolation. Under 1 minute per run. Cap 10 minutes.

## Inputs

voynich-research 816e49d8; ZL3b-n.txt sha256 bf5b6d4a...; IT2a-n.txt sha256 7f27a8b0....
The imported modules have no commits since T632's (1f474940).
