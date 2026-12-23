# T1148 plan: replay of T472 (F560)

Written before any replay run. Rule: issue 751.

## Commands

From the worktree root. `scripts/t472_cycle_tables.py` runs unchanged, with no wrapper or patched copy. Its own
WORKERS argument is 1. Seeds are the script's own (`472-{kind}-{n}-{level}-{layout}-{rep}` and `472c-...`).

```sh
R=~/Source/voynich-research; DL=~/Source/voynich-log/dl; OUT=<new scratch folder under /private/tmp/claude-501/>
run() { gtimeout 3600 nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t472_cycle_tables.py \
  $R $DL/bible $OUT/work $DL $OUT 1 "$1"; }
run control 2> $OUT/control.log
run report  > $OUT/report.stdout
```

The `voynich` phase is not run: T472 did not run it (control-failed).

No script calls `solver/target/release/anneal`, so no solver is built.

Research checkout at 816e49d8.

## Run time

Timing only (no result printed): init 0.2 s, one layout A job 3.4 s, one layout B job 6.6 s. There are 240 jobs, so
about 20 minutes. This is under 1 hour: the full control is replayed, with no subset.

## What is compared

- `control.jsonl`, `control.log`, `t472.md`: SHA-256 against `results/t472/`. If a hash differs, the JSON rows are
  compared value by value.
- Every number in `t472.md` and in row F560, and the numbers in Amendment 2 of `results/t472/plan.md`.
- `control.jsonl` is over 100 kB, so only its hash is committed (`replay/texts.sha256`).

Out of scope, stated now: the tables in `control_v1_failed.md` and `control_v2_segmentation.md` came from a diagnostic
that was never committed. No committed command reproduces them. Neither is a decisive number.

## Verdict

Supported if every decisive number reproduces or the files are byte-identical. Refuted if a decisive number differs.
Undecided if a script cannot run.
