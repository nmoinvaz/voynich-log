# T1247: replay of T872

**Supported.** T872's four CSV files regenerate byte-identical, and every number in its README and
in F956 follows from them. No decisive number differs.

## Commands

From the worktree root, one process at `nice -n 10`.
`py` = `uv run -q --no-project --with numpy python -I -B`;
`A` = `~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl`.

| # | Command | Exit | Expected | Log |
|---|---|---:|---:|---|
| 1 | `py scripts/t872_gate.py A --verify` | 2 | 2 | replay/run1.log |
| 2 | `py scripts/t1247_t872_gate.py A` | 2 | 2 | replay/run2.log |
| 3 | `py scripts/t872_gate.py A --verify --mutate=gap` | 1 | 1 | replay/run3.log |
| 4 | `py scripts/t872_gate.py ~/Source/voynich-research --verify` | 1 | beside | replay/run4.log |

Each took under 1 s. `scripts/t1247_t872_gate.py` differs from the original only in its `OUT` line.
No subset, worker pool or solver. Home paths in the logs are written as `~`.

## Files

| File | Against results/t872 |
|---|---|
| coverage.csv | byte-identical |
| margins.csv | byte-identical |
| gate.csv | byte-identical |
| trials.csv | byte-identical |

plan.md and README.md of T872 are prose and were not regenerated.

## Numbers

"Logged" is F956 and results/t872/README.md. Pairs are ZL3b, IT2a.

| Number | Logged | Replayed | Match |
|---|---|---|---|
| Eligible labels | 115, 120 | 115, 120 | yes |
| Eligible lines | 3,002, 3,529 | 3002, 3529 | yes |
| Mixed labels | 69, 80 | 69, 80 | yes |
| Matched on page and n | 16, 12 | 16, 12 | yes |
| Matched on page, n and k | 7, 11 | 7, 11 | yes |
| Lost to matching k | 9, 1 | 9, 1 | yes |
| Matched lines | 12, 16 | 12, 16 | yes |
| Variable strata | 3, 5 | 3, 5 | yes |
| Null calls of 200 | 2, 9 | 2, 9 | yes |
| Plant calls of 200 | 23, 93 | 23, 93 | yes |
| Exact plant power, README | 9.23%, 45.51% | 9.230215%, 45.505998% | yes |
| Exact plant power, F956 | 9%, 46% | 9.230215%, 45.505998% | yes |
| Significant X from | 6, 7 | 6, 7 | yes |
| Maximum X | 6, 8 | 6, 8 | yes |
| Required calls (null, plant) | 16, 160 | 16, 160 in the script | yes |
| T863 inventories and X reproduced | yes | yes (run 1 passes `reproduce`) | yes |
| Fixtures pass | yes | yes | yes |
| Removed gap example fails | yes | yes (run 3) | yes |
| `gate --verify` exit at the power stop | 2 | 2 | yes |

## Disagreement with the text

No numeric or rounding slip.

One caveat in F956 is out of date: "the README's replay line omits the three trailing arguments that
an imported module reads" (findings.csv:957). That was true at d46fd33f. Commit e68ede4a added them
(results/t872/README.md:33-34). Run 4 confirms the short form fails with `IndexError` in
`datatypes_screen.py:39`.

## Scope

This reruns the same code on the same transliterations. It does not independently check the method.
T872 stopped at its power gate, so no matched contrast exists to replay.

The ZL3b-n.txt and IT2a-n.txt inputs have the SHA-256 values recorded in results/t840/gate.csv.
