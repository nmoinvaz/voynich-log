# T1255 plan: replay T1130

Base f756895f (origin/main). Solver revision 73d38a1c, not used.

Script: `scripts/t1130_recount.py`, unchanged. Standard library only, so no
numpy. No seeds, no multiprocessing, no import of t156_161.py.

Data: `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt` and `IT2a-n.txt`.

| File | SHA-256 |
|---|---|
| ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |

The script writes to `results/t1130` next to its own parent folder. It is
therefore copied byte for byte into a scratch tree under /private/tmp/claude-501,
and the outputs are then copied to `results/t1255/replay/`.

`py` is `nice -n 10 uv run -q --no-project python -I -B`, with
`DATA=~/Source/voynich-log/dl`.

In the scratch tree (regenerate):

    py scripts/t1130_recount.py --gate
    py scripts/t1130_recount.py

In the worktree (the result file's replay commands, read only):

    py scripts/t1130_recount.py --gate --verify
    py scripts/t1130_recount.py --verify
    py scripts/t1130_recount.py --mutate     # must exit 1

Expected time: under 1 minute in all. The `--mutate` step took 0.13 s. Full
replay, no subset.

Compare: the seven CSV files byte for byte, every number in
`results/t1130/README.md` and `plan.md`, and findings row F1217.
