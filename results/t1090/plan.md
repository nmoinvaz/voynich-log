# T1090 · Replay of T624

Fixed before any replay run.

## Commands

From the worktree root, with T624's committed scripts unchanged and their own seeds (624, 6240):

```sh
nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t624_variants.py \
  ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl \
  > results/t1090/replay/t624.md
```

The same command with `--mutate=no-plant` appended, output to
`results/t1090/replay/mutate.txt`. It must stop with 0 plant hits before the manuscript.

The solver is not used. numpy is added because imported modules may need it.

Inputs, `voynich_20261028/data` at research revision 816e49d8 (SHA-256):

- ZL3b-n.txt bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc
- IT2a-n.txt 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5

## Run time

One control test at 499 draws took 0.02 s on a synthetic fixture. The full run has 40 such tests
and two manuscript tests at 4,999 draws: under one minute. No subset. Cap 600 s per command.

## Comparison and verdict

Compare `replay/t624.md` with `results/t624/t624.md` byte for byte, and every number in
`results/t624` and F697. Supported if every decisive number reproduces exactly; refuted if a
decisive number differs; undecided if a script cannot run.
