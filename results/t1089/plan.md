# T1089 · Replay plan for T621

Written before any replay run. Full replay, no subset.

Scripts run unchanged from origin/main: `scripts/t621_forms.py` and the modules it imports.
The imported modules read `sys.argv[1..4]` at import, so the four arguments from the T621
README are passed as written. No solver and no worker pool are involved.
The script writes only to stdout.

Input: `voynich_20261028/data/ZL3b-n.txt`, sha256
`bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`.

Seeds are the script's own: Random(621) for shuffles and plants, 6210 to 6215 for the
500-permutation nulls.

## Commands

From the worktree root:

```sh
nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t621_forms.py \
  ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl \
  > results/t1089/replay/t621.md
cmp results/t621/t621.md results/t1089/replay/t621.md
```

Then the recorded mutation, the same command with `--mutate=no-plant` appended, output to
`results/t1089/replay/mutate.txt`. It must exit non-zero with "plant missed".

## Run time

A 10-permutation step took 1.0 s for finals and 0.3 s for plumes. At 500 permutations and
six scorings this is about 3 to 4 minutes, plus about 2 minutes for the mutation.
The cap is 1 hour per run.

## Comparison

Every number in `results/t621/t621.md` (byte comparison), `results/t621/README.md` and
findings row F691. The script does not print F691's statements about alternate readings
(f86v3, f52r) or about standalone @243; words beyond its audit table. These are read from
the raw ZL lines.

Verdict rule: supported if every decisive number reproduces exactly; refuted if one differs;
undecided if a script cannot run.
