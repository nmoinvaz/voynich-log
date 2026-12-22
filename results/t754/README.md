# T754 · Does the junction survive joining the doubtful spaces?

Issue #357. Plan: `plan.md` (committed with the script and controls before the gate). Gate: `gate.md`. Tables: `tables.md`. Graph: `t754.svg`.

**Call: mixed.** The gate passed (random joins within 1 SE in 20/20, 20/20, 19/20, 20/20 copies). Joining every doubtful space weakens both halves of item 2 toward zero in both readings, but by 0.8 to 1.8 paired SE, never more than 2. Writing fails because ZL same_z (+1.78 SE) and GC2a mi_z (-1.26 SE) and GC2a same_z (+1.74 SE) exceed 1 SE. Readers' choice fails because no half passes 2 SE.

| Reading | Half | As read | Joined | Change | Paired SE | Change/SE |
|---|---|---|---|---|---|---|
| ZL | mi_z | +67.77 | +53.61 | -14.16 | 18.40 | -0.77 |
| ZL | same_z | -6.77 | -4.23 | +2.54 | 1.43 | +1.78 |
| GC2a | mi_z | +81.93 | +60.38 | -21.55 | 17.17 | -1.26 |
| GC2a | same_z | -8.91 | -5.83 | +3.08 | 1.77 | +1.74 |

## Beside the call (not in the rule)

Random joins also move item 2 the same way. The gate copies' mean change, against the real change:

| Reading | Half | Random mean change | Real change | Mean random SE |
|---|---|---|---|---|
| ZL | mi_z | -9.51 | -14.16 | 16.56 |
| ZL | same_z | +1.06 | +2.54 | 1.60 |
| GC2a | mi_z | -11.87 | -21.55 | 16.97 |
| GC2a | same_z | +1.39 | +3.08 | 2.02 |

The gate asks for a change within 1 SE, and the paired SE is large, so the gate passes while random joining still pulls the same direction. Real joins move item 2 further than random ones in all four cells. This comparison was not pre-registered and has no SE here.

Section A and B separately agree in sign everywhere. Same-glyph observed over expected rises from 0.73–0.80 as read to 0.79–0.92 joined.

## Files

* `plan.md`, `gate.md`, `gate_*.json`, `score_*.json`, `verdict.json`, `tables.md`, `repro.json`, `*.log`, `done.*.txt`
* Fixture log and four mutation logs (`fixture_--mutate=*.log`) fail as intended.
* Scripts: `scripts/t754_join.py`, `t754_run.sh`, `t754_graph.py`.

"Pooled A and B" is read as the mean of the A and B z values (see `plan.md`).
