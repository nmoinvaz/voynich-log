# T1266: recount of T677's opening pairs against the panel (#869)

Written and pushed before any check. Python 3.10.0 standard library, one process, below-normal
priority. Solver not run (`solver/` at 73d38a1c, not built).

## Order

1. This plan.
2. Voynich counts from `results/t677/{plan.md,report.md,tables.md,gate.md}` and F767 alone,
   pushed before any T389, T658 or T677 script is opened.
3. Read the reviewed scripts for unstated conventions only. Rewrite each in `scripts/t1266_*.py`.
   Nothing of theirs is imported or run. The panel loaders cannot be guessed from the four files,
   so the panel counts are not blind to the code.
4. Compare. Push the recount before running anything of theirs, if at all.

Not read for the recount: `paras.json`, `gate.json`, `gate.log`, `score.log`, `scores.json`,
`scores.md`, and T658's and T389's result files. Seen beforehand: issues #280, #698, #861 and
ledger row F1220.

## Deciding rows, exact

Every row below must match. Any miss refutes.

| Quantity | Match |
|---|---|
| Excess pairs per Voynich reading and per passing panel text | equal |
| Gate pass or set aside, per row of the gate table | equal |
| Paragraphs, lines, eligible pairs, per row | equal |
| Eleven named classes per text | same symbols, same order |
| Shortages kept and displaced | equal |
| Per pair in `tables.md`: observed, pass, displaced-by | equal |
| Per pair: expected (6 decimals), ratio (4) | equal as printed |
| Per pair: upper, lower, two-sided, BH-p, orientation-upper | relative difference at most 1e-6 |
| Same-opening O/E per text and language | equal at 3 decimals |

Expected counts and tail probabilities are computed from exact integer counts, not from draws.

## Deciding rows, draw-based

Each reviewed value must lie within centre +- 3 SD, estimated from my own draws with my own seeds.

| Value | Own draws | Centre | SD |
|---|---|---|---|
| Found 16/20 or more, per gate row | D planted draws per eligible pair, D >= 100 | sum of P_i, P_i = P(Bin(20, q_i) >= 16), q_i = (hits + .5)/(D + 1) | sqrt(sum P_i (1 - P_i)) |
| Clean shuffles with no call (of 20) | N unplanted shuffles per row, N >= 1000 | 20 r, r = (shuffles without a call + .5)/(N + 1) | sqrt(20 r (1 - r)) |
| Calls in 20 shuffles | the same N shuffles | 20 m, m = (calls + .5)/(N + 1) | sqrt(20 v), v = larger of the sample variance and m (1 - m) |

A replay of the reviewed seeds, if done, is reported beside and does not decide.

## Beside

Numbers in the prose of `report.md` and F767 that are not in the tables above (line ranges, the
1.25 to 1.73 range, "198 lines", T658's 89 rows) are checked where the data allows. A miss is
listed in `checks.csv` as a text row and does not decide. One is known already: F1220 records that
F767's "397-1,200 lines" should start at 391.

## Verdict

- supported: every deciding row matches or is within tolerance.
- refuted: one deciding row fails under the unstated-steps readings, with the case given.
- undecided: a deciding check cannot run, for example a panel source that is not on this machine.
