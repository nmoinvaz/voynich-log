# T1717 plan: independent recount of T1701

Issue #1322. Recomputes T1701 (page lean across the page turn, pooled over five choices) with the
Python standard library. Written and pushed before any check. No decoding.

## Sources and exposure

* Before the first saved counts: `results/t1701/`, `results/t1674/` and `results/t1663/` README.md
  and plan.md, and the T1701, T1674, T1663 and T1679 rows of `tasks.csv`.
* Also read, since those three do not define the run twins: `results/t1679/plan.md` and
  `results/t1679/t1639_pairs.md`. `results/t1607/pairs.json` is the stated glyph twin list.
* Reused: `scripts/t1672.py` (an earlier recount of T1663 from this laptop) for the IVTFF parse.
* Not blind for T1663: the T1677 handover note says an earlier session on this laptop read
  `t1663.py`, `t1600.py` and `t442_ivtff.py`. This session has opened none of them. No session here
  has a note of reading `t1701` or `t1674` scripts.
* No `t1701`, `t1674` or `t1663` script is opened, imported or run before the first counts are
  pushed. No JSON file under `results/t1701/` or `results/t1674/` is opened before then either.

## Data

`~/Source/voynich-log/dl/ivtff/IT2a-n.txt` and `GC2a-n.txt`, checked by SHA-256. `solver/` on
origin/main is at 73d38a1c and is not used.

## Order

1. Cells: lines, tokens, `V`, scored pages, pair counts. No `O - E`.
2. Forecast: 1,000 planted copies (seed 17011), 10,000 page orders (seed 1701).
3. Positive control, 20 copies (17012), and the unplanted arm, 20 copies (17013). Pushed before any
   page score.
4. Score. Pushed. This is the blind pass, on this runner's own draw streams.
5. Read the T1701, T1674 and T1663 scripts. Adopt their conventions where the report or row leaves a
   step unstated, and list each in an unstated-steps table with its effect.
6. Compare, then a second full run under another `PYTHONHASHSEED`, compared with `cmp`.

## Tolerances

* Exact (to the last printed digit): line, token, cell, page and pair counts; `E`, `V`, `O`, `z`;
  every `r` and `D`. Where T1701's JSON stores more digits than the report, `z`, `r` and `D` match
  within 1e-9.
* Draw-based (every `p`, forecast, control and unplanted count, and null range): within
  `4 * sqrt(SE_target^2 + SE_own^2)` plus half the last printed digit, with the draw count the
  target's code ran. Where a `p` or share is 0, 1 or `1/(draws+1)` in either run, each SE is
  `sqrt(pbar (1 - pbar) / n)`, `pbar = (hits_target + hits_own + 1) / (n_target + n_own + 2)`.
* For a null range end (middle 95%), the SE is the bootstrap SE of that order statistic in this
  run's null.
* Gates decided by draws are judged by the same rule.
* `V >= 4` is compared as exact fractions. `p < .01` is compared as a hit count, at most 99.
* A value that depends on set or dict order is reported over hash seeds 0 to 4.

## Deciding rows

The values the issue's hypothesis names:

1. `IT2a` pooled `r` consecutive .459, far .139, `D` .320.
2. `IT2a` `p` .0001 over 10,000 orders.
3. `IT2a` forecast 1,000 of 1,000 (gate: at least 970).
4. `IT2a` positive control 20 of 20 (gate: at least 18).
5. `IT2a` unplanted arm 0 of 20.
6. `GC2a` `D` .328.
7. Currier B consecutive pairs, `IT2a` 204 (the issue gives one count).
8. The gate outcomes and the call, `supported`.

The per-class, same-leaf, facing, language and other-reading tables are checked and reported but do
not decide. `GC2a`'s other values are reported the same way.

## Verdict

* **supported**: every deciding row matches and the gates and the call follow.
* **refuted**: a deciding row fails, with a concrete case.
* **undecided**: a check cannot run (hash mismatch, missing input, two runs that differ).

If a logged value reproduces only under an older loader, it is judged under that loader and the
committed loader's value is reported beside it.

## Controls on the check itself

* The compare script is run once with one target value changed per deciding row. Each must fail.
* One process, below-normal priority.
