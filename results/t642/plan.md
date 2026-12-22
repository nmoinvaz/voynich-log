# T642 plan (issue #251)

Question: on T610's streams with wrong word splits, does the best possible key outscore the key the search finds? Our own cipher texts only. The Voynich is never scored.

Committed before the first score. `precheck.md` counts units and windows only.

## Cells

T580 B 900 and T535 B 610, seeds 0-2: T610's arms mdl, a, b3, b10, c3, c10 and oracle (42 cells), and the true-splits reference (6 cells; T587's stored rows). Each fit stream is rebuilt with T610's functions and seeds and must match the stored keyed units, fit units and windows. Both keys are scored on that same stream, so they share every unknown id and every window.

## Best key

- Each keyed unit takes the true letter (the model's own letter; j folds to i and v to u only if the model lacks the letter) it has most often over its **fit-stream tokens** in rightly split words. This is the rule T436 used for F509.
- **Units with no true letter** (only in wrongly split words; 40-48% of keyed units and 14-23% of fit tokens in the mdl-split arms): each fit token votes for the true letters of the glyphs it covers, one vote per glyph. No found key is used.
- **Ties** go to the lowest letter index.
- **Unknown ids** (-1 rare, -2 doubted) stay as they are in the stream.

## Scores

Score mode returns two numbers, both divided here by the stream's whole 5-letter windows.

- **Letter model** (decides): the n-gram log probability. This is what T610 stored as `solve_score`, and what the issue's rule names.
- **Objective** (beside): the letter model less the letter-share penalty. This is what the annealer maximizes, and what T436 compared. The penalty is never negative, so a best key whose objective beats a stored `solve_score` also beats that found key's objective. Found keys were not stored; their objective is known only for the rerun cells.

## Controls (first; any failure stops the task)

| Control | Pass |
|---|---|
| One solve per arm rerun for its found key: mdl, a, b3, b10, c3, c10 and true on T580 seed 0, oracle on T580 seed 2 | rerun and score mode both return the stored `solve_score` to 1e-9 |
| The oracle cells that read .95 or more of their fit words: T580 seed 2, T535 seeds 0 and 2 | best key's letter-model score within 1% of the stored `solve_score` |

No oracle cell reads .95 of all its words (the maximum is .604), so the second control is read on the words the key was fit on.

## Rule (the issue's; fixed before running)

Over the cells whose found key reads under .20 of all words (T610's `acc_all`; 38 cells, oracle's failed cells among them; the true-splits reference is not one):

| Verdict | Condition |
|---|---|
| Search at fault | best key outscores the found key in >= 2/3 |
| Model at fault | found key outscores the best key in >= 2/3 |
| Mixed | otherwise |

"Outscores" is strict, on the letter model.

**Limit, stated before scoring:** the two verdicts are not equally strong. A best key that outscores the found key proves the search missed a better key. A found key that outscores the best key shows the model prefers a wrong reading over this key, but another assignment of the units with no true letter could score higher still.

## Beside the rule (decide nothing)

- The same count on the objective.
- T610's ceiling key (votes over every rightly split word, not only fit tokens).
- In the rerun cells, T436's fallback: units with no true letter keep the found letter.
- The count without the oracle cells.

## Amendment (coordinator's decision on #251; after the controls, before any verdict cell was scored)

- **Controls.** The rerun control passed, 8 of 8. The 1% reading-cell control **failed** and stays reported as failed: gaps of 16.1-17.8% as first committed (the best key folded v to u, which the model keeps apart), then 1.08, 1.45 and 1.32% with the lookup fixed (`diag.log`).
- **Fix.** The best key takes the model's own letter, as written above. The first version of this plan said "v=u".
- **Rule.** It replaces the two verdict rows above. With margin = (found - best) / |found| on the letter model:

| Cell counts as | Condition |
|---|---|
| Search at fault | best key outscores the found key |
| Model at fault | margin > 2% (above the 1.45% seen in cells that read) |
| Neither | margin from 0 to 2% |

The verdict still needs one side in >= 2/3 of all cells that read under .20, neutral cells included in the denominator, else mixed.

- Margins are reported against the reading cells' baseline, and `t642.md` states this amendment next to the verdict.
