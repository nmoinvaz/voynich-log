# T844: a better stochastic search against the split/key barrier

**Verdict: refuted.** Parallel tempering at 512,000,000 move-attempts per solve (4x T618's budget) reads our own ciphers with blind word splits at a median of .106 (tune, T580 B seed 900), .110 (held-out T535 B seed 610) and .093 (held-out T580 Pliny B). Both held-out medians are below the .30 bar.

Full report: [report.md](report.md) and [final/report.md](final/report.md). Plan: [plan.md](plan.md). Gate: [gate.md](gate.md). Frozen configuration: [freeze.md](freeze.md). Rows: `final/cells.jsonl`, `final/pinned.jsonl`.

## Correction to the report

The report says the found state out-scores the truth-pinned state on eight of nine cells. Its own table (`final/pinned.jsonl` against `final/cells.jsonl`) shows six of nine: positive for T535 seed 2, T580 seeds 0 and 1, and all three Pliny seeds; negative for T535 seeds 0 and 1 and T580 seed 2. The reading stands: in most cells the order-5 letter objective scores a wrong reading (.07 to .11) above the truth-pinned state, so the objective, not only the search, keeps the solver from reading these ciphers.

The objective-change plan filed on this branch (d9d466d2) was reverted (b86df571) and is not part of this verdict.
