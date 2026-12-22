# T650 plan (issue #259)

Question: does the found key still outscore the best key that keeps every true letter, on T610's wrongly split streams? Our own cipher texts only. The Voynich is never scored.

Committed before the first pinned solve.

## Cells

The 36 T642 cells that read under .20 and are not oracle cells: T580 B and T535 B, arms mdl, a, b3, b10, c3, c10, seeds 0-2. Streams, true letters and scoring come from `scripts/t642.py`, unchanged.

## Pinned solve

- **Pinned:** every keyed unit with a true letter gets it as a fixed id (the solver's crib input). The letter is T642's best key: the most frequent true letter over the unit's fit-stream tokens in rightly split words.
- **Free:** every other keyed unit (38-48% of units).
- **Unchanged from T610:** 1,000,000 moves x 128 restarts, order 5, start noise .001, solver seed `587-<text>-mdl-<seed>`, same binary. No solver change.
- **Unknown ids** stay as they are, so the pinned key is scored on the same windows as the found key.

## Score and margin

The score is the letter model's log probability per whole 5-letter window, as T610 stored it in `solve_score` and T642 used. The annealer maximizes this less the letter-share penalty; that objective is reported beside and decides nothing.

margin = (found - pinned) / |found|

## Rule (the issue's; fixed before running)

| Verdict | Condition |
|---|---|
| Model at fault | margin > 2% in >= 24 of 36 |
| Search at fault | pinned key outscores the found key in >= 24 of 36 |
| Mixed | otherwise |

T580 B and T535 B are reported apart beside the pooled count.

## Controls (first; any failure stops the task)

| Control | Pass |
|---|---|
| T580 true splits, seed 0, pinned | within .1% of T642's best key, and reads >= .98 of all words |
| T580 mdl seed 0, nothing pinned | returns the stored `solve_score` to 1e-9 |
| The six T580 seed-0 cells, pinned | score not below T642's fallback key |

- **True splits have no free unit** (all have a true letter), and the solver cannot anneal with none free. That control runs 0 moves and 1 restart. It tests that the fixed ids reach the solver with the right letters, not the search.
- The six pinned T580 seed-0 solves are also six of the 36 cells.

## Limits, stated before running

- The pinned score is what the annealer reaches, not a proven maximum. A found key that outscores it shows the letter model prefers a wrong reading over every pinned key **the search found**.
- The pinned solve maximizes the penalized objective, not the score the margin is taken on.
