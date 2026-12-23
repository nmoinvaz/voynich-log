# T1205 plan: replay T654

Scripts run unchanged from the worktree (origin/main d3e2c01b). Data: research checkout at 816e49d8
and `~/Source/voynich-log/dl`. No solver, no multiprocessing pool, no patched copy, no wrapper.
NumPy is the only extra package (Python 3.14.7, NumPy 2.5.5). One process at nice -n 10.
Seeds are fixed in the scripts: Random(654) for controls, Random(653) for the bootstrap.
Neither script uses `js()`.

Input SHA-256:

    bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc  ZL3b-n.txt
    7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5  IT2a-n.txt
    b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f  GC2a-n.txt

## Commands

The command in results/t654/README.md, with output to the scratch folder instead of `diff`:

    py() { nice -n 10 uv run -q --no-project --with numpy python -I -B "$@"; }
    A=(scripts/t654_endpoints.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl)
    py $A > results/t1205/replay/tables.md          # run twice (second to tables_run2.md)
    py $A --mutate=left|self|plant|sign              # one run each; all four must fail

## Time

Imports, the fixture and one ZL read took 0.6 s. The full replay (six short runs) is expected
to take under 10 minutes, so there is no subset. Cap: 30 minutes per run.

## Scope

Every number in results/t654/README.md and tables.md and in the F734 row. `tables.md` is compared
byte for byte. The four mutations carry no logged number; they check that the README's
"deliberate failures" still fail.
