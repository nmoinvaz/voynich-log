# T1103 plan: replay T759

Issue #706. Committed before any replay run.

## Scope

Full replay, no subset. The T759 runs took about two minutes in total (done.*.txt).
Small step timed: the fixture, 7.8 s wall at load 128. Expected total under 30 minutes of one process.

## Commands

Run in this order, one process at a time at nice 10, from the worktree root.
T759 ran the two readings of a phase in parallel; here they run one after another.

    scripts/t1103_t759_run.sh fixture
    scripts/t1103_t759_run.sh fixture --mutate=any      (also cut, lastglyph, strict)
    scripts/t1103_t759_run.sh gate ZL3b
    scripts/t1103_t759_run.sh gate IT2a
    scripts/t1103_t759_run.sh score ZL3b
    scripts/t1103_t759_run.sh score IT2a
    scripts/t1103_t759_run.sh report
    nice -n 10 uv run -q --no-project --with numpy python -B scripts/t1103_t759_graph.py

Seeds are the scripts' own (759). PYTHONHASHSEED=0, Python 3.14 and numpy, as the runner sets them.
No solver is called.

## Patched copies

- `scripts/t1103_t759_run.sh`: script and output folders point at this worktree and `results/t1103/replay/`.
- `scripts/t1103_t759_graph.py`: output folder `results/t1103/replay/`.

## Comparison and rule

Byte comparison of each file in `results/t759` against its replay. Tracebacks, timestamps and the graph footnote may differ
in paths, times and host; those are compared after removing them.
Decisive: every number in gate_*.json, score_*.json, t759.md and findings F851, and the two "do not pair" calls.
Supported if all reproduce; refuted if one differs; undecided if a script cannot run.
