# T1210 plan: replay T720

Written before any replay output. Verdict rule: the issue's (supported if every decisive number reproduces exactly or files are
byte-identical; refuted if one differs; undecided if a script cannot run).

## Commands

`nice -n 10 bash scripts/t1210_run.sh` from the worktree root, one process. Each step is

    uv run -q --no-project --with numpy python -I -B scripts/<t720 script> \
      ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl results/t1210/replay <mode>

| Script | Modes |
|---|---|
| t720_gate.py | `fixture`, `fixture --mutate=plant`, `calib6`, `calib10`, `g10 READING CELL` (ZL3b, IT2a; 1A 2B 3A 3B 5B A-1A) |
| t720_real.py | `real ITEM READING` (6, 10; ZL3b, IT2a) |
| t720_report.py | `results/t1210/replay gate`, then `score` |
| t720_diag6.py | `0 5`, `5 10`, `10 15` |
| t720_ctrl10.py | none |
| t720_graph.py | `results/t1210/replay` |

Scripts are unchanged; no patched copies. Seeds are the scripts' own. No solver. Research checkout at 816e49d8.
The `beside` mode and item 6 gate runs are not replayed because T720 did not run them.

## Scope and run time

Full replay, no subset. One `measure` call on hand 1 took 9.5 s under load; item 10 values take .02 s. Estimate 30-45 min.

## Checks

Byte comparison of every file in results/t720 that a script writes. Numbers in results/t720/plan.md and findings rows F826, F827
that no script writes (derived errors, standard errors, the design-check table from results/t692/gate) are recomputed by
`scripts/t1210_compare.py`. ORDER.md (times and hashes) is hand-written and not replayed; its final hashes are checked.
Drift rho and p do not arise.
