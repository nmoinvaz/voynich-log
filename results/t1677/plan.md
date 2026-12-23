# T1677 plan: independent recount of T1669

Issue #1280. Written and pushed before any count of this task.

## Read before the counts

- `results/t1669/{README,plan}.md` and `results/t1663/{README,plan}.md` from `origin/runs/i1272-t1669`.
- `results/t1607/plan.md` from `origin/runs/i1210-t1607`.
- `results/t1600/plan.md` from `origin/runs/i1203-t1600`.
- The T1607, T1663, T1669 and T1677 rows of `tasks.csv`. `findings.csv` has no row for them.
- My own `scripts/t1668_recount.py` (branch `runs/i1271-t1668`). Its loader and twin code are reused.

Not read before the counts: any t1669, t1663, t1607, t1600 or t442 script, and every JSON result of
T1669, T1663 and T1607, `pairs.json` included.

## Exposure

- I recounted T1652 (T1658) and T1661 (T1668), and wrote T1615 and T1640.
- My handover notes say that T1658 read `t1600.py`, `t442_ivtff.py` and `t442_load.py` after its
  blind push. They also record that the T1600 loader keeps the letters inside braces. So the loader is
  not fully blind. This session has not reopened those files.
- The task message says that no T1600 script was read. My notes say otherwise for T1658.

## Choices made blind

- Twins are rebuilt from `GC2a` under T1600's plan and T442b's table, not read from `pairs.json`.
- A locus needs locator `@` or `+` and a type starting `P`. `fRos` is in.
- A dropped word holds its place as a neighbor, and leaves the line before positions are counted.
- Class types are distinct kept words of the loaded lines. Ties go by glyph string.
- Each null has its own `random.Random(1669)`. Groups are scored on the same permutations.
- Redeals are drawn from exact hypergeometric tables with integer weights, not by shuffling lists.
- The plant draws the number of A tokens among the plus-sign pages of a stratum from Fisher's
  noncentral hypergeometric, then deals each side at random. It is the distribution of the stated
  Bernoulli-and-redraw step.
- Neighbors alone uses the same redeals as the keyed null.
- `V >= 2` is compared as exact fractions. A permuted statistic counts if it is at least the observed
  one minus 1e-9. Draws within 1e-6 of a bar are counted and reported.

## Tolerances

- Exact values (lines, words, tokens, cells, pages, classes, `E`, `V`, `z`, `x`, `x0`, `x / x0`, `V`
  ratio) match to the last printed digit.
- Draw-based values match within `4 sqrt(SE_target^2 + SE_own^2)` plus half the last printed digit.
  Draw counts are the plan's (10,000, 1,000, 200, 20) until the code is read, then the code's.
  - Shares, counts of copies and p: binomial SE. At 0, 1 or the floor `1/(draws+1)` in either run,
    both SEs come from `pbar = (hits_t + hits_o + 1) / (n_t + n_o + 2)`.
  - Means over draws: own standard deviation over `sqrt(draws)`.
  - Percentiles and medians: `sqrt(q (1-q) / n) / f`, with `f = 2h / (Q(q+h) - Q(q-h))` from my own
    draws. `h` is .005 with 10,000 draws and .04 with 200.
  - The largest of N draws has no usable SE. It is reported and never decides.
- A gate decided by draws is judged by the same rule.

## Deciding rows

`ZL3b` unless said:

- lines, mid-line twin words, token entries, two-pair words, dropped neighbors, both class lists;
- cells, pages, `z` of every cell with and without keys, the `V` ratio;
- forecast count and gate, positive control count and gate;
- `x`, `x0`, `x / x0`, p, and the call;
- the other values the issue's hypothesis names: calibration median, neighbors alone, `IT2a`
  `x / x0`, and Currier A (cells, `x0`, `x`, p with and without keys).

Side rows, compared and reported: the null summaries, per-pair and single-key tables, the other
`IT2a` values and T1663's own design.

**supported** if every deciding row matches and the gate outcomes and call follow. **refuted** if one
fails, with its case. **undecided** if a check cannot run. If the logged values need the old brace rule,
judge under it and report the committed loader beside it.

## Runs

`py -3.10 -B -s`, standard library, one process, below-normal priority. Two full runs, under
`PYTHONHASHSEED` 0 and 4, must be byte-identical. Solver at 73d38a1c; this task does not use it.
