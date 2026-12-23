# T1101 plan: replay T721

Committed before any replay run.

## Scope

Full replay, both readings (ZL3b, IT2a), all phases. No subset.

## Commands

T721's scripts run unchanged. `scripts/t1101_t721_run.sh` is a sed copy of `scripts/t721_run.sh` with only S (this worktree's scripts) and OUT (`results/t1101/replay`) changed.

    scripts/t1101_t721_run.sh fixture
    scripts/t1101_t721_run.sh gate
    scripts/t1101_t721_run.sh score
    cp results/t721/notes.md results/t1101/replay/notes.md
    scripts/t1101_t721_run.sh report

notes.md is hand-written and the report phase appends it, so it is copied in; it is not replayed output. The fixture is also run with --mutate=lastgap, strict and cut, which plan.md of T721 says must fail.

Each run keeps the original flags: PYTHONHASHSEED=0, nice 10, one process, python3.14 (`-P -s -B`), --with numpy. Seeds are in the script (721). No solver, no pool.

Inputs: ~/Source/voynich-research at 816e49d8, ~/Source/voynich-log/dl/ivtff, worktree scripts at 1c54f06a.

    ZL3b-n.txt sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc
    IT2a-n.txt sha256 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5

## Expected run time

Measured small steps under load average about 100: the fixture 7 s; one 10,000-draw null on 452 synthetic pairs 29 s. The gate builds 2 nulls, the score 6 (the opener sets are about 2.3 times larger). Expected 5 to 10 minutes in all. Cap: 1 hour.

## Comparison

gate_*.json and score_*.json byte for byte and value by value against results/t721; t721.md and the phase logs byte for byte; then each number in F811 and in notes.md.
