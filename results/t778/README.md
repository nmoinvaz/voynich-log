# T778: do restarts after a plant stem carry the ch/sh lead-in? (issue #381, exploratory)

## Answer

Yes, by the pre-registered pooled rule: the call is **start**. The rest R of a `ch`/`sh` word that is the first word after a drawing gap
is a more common mid-line word than the rest of a mid-line `ch`/`sh` word of the same prefix, length and whole-word frequency
(ZL3b D +0.718, IT2a D +0.732, intervals above 0, both gates passed 20 of 20). The tables and scripts print `prefix` for `start`.
The effect is about half the line-start effect on the same pages (D +1.3 and +1.4), and part of the pooled value is language mix: A alone is +0.48 and +0.43, B has too few units to say.

## Acceptance

| Item | Result |
|---|---|
| plan.md with unit counts and both gates, before any observed D | `c6b074e3` (plan, counts); gates `45200b9d`; scores after |
| Gate (a) prefix plant called prefix, 16 of 20 | ZL3b 20, IT2a 20 |
| Gate (b) lexical plant called lexical 16 of 20, prefix at most 4 | ZL3b 20 (0 prefix), IT2a 20 (0) |
| Report with every table, one SVG | `tables.md`, this file, `t778.svg` |
| Rule | unchanged from the issue; no amendment |

## D, A and B pooled (decides)

| Reading | Restart units (in included strata) | D | 95% interval | Call |
|---|---:|---:|---|---|
| ZL3b | 181 (171) | +0.718 | +0.407 to +0.966 | start |
| IT2a | 190 (181) | +0.732 | +0.465 to +1.006 | start |

Plant means for scale: prefix plant +2.05 and +2.09; lexical plant -0.07 and -0.08 (ZL3b, IT2a). Observed D is about a third of a full prefix plant, as in T776.

## Beside and post hoc

| Reading | Unit set | Units (in included strata) | D | 95% interval |
|---|---|---:|---:|---|
| ZL3b | restart, A only | 147 (139) | +0.480 | +0.140 to +0.724 |
| ZL3b | restart, B only | 34 (26) | +0.087 | -0.636 to +0.518 |
| ZL3b | last word before a gap | 144 (132) | +0.255 | +0.020 to +0.501 |
| ZL3b | line starts on the same pages (T776 rule) | 108 (99) | +1.326 | +1.001 to +1.582 |
| IT2a | restart, A only | 161 (152) | +0.430 | +0.185 to +0.683 |
| IT2a | restart, B only | 29 (21) | +0.144 | -0.732 to +0.495 |
| IT2a | last word before a gap | 160 (147) | +0.234 | -0.001 to +0.496 |
| IT2a | line starts on the same pages (T776 rule) | 102 (89) | +1.440 | +1.089 to +1.726 |

* Pooled D (+0.72) is larger than A alone (+0.48) and B alone (+0.09 and +0.14). Restarts are 81% A (147 of 181 in ZL3b) while the mid-line pool is 34% A (2,425 of 7,160), so the pooled comparison also compares languages. The lexical plant cannot see this because it draws from the same pool. The A-only rows compare A restarts with A mid-line words and stay above 0 in both readings; they are post hoc and carry no gate.
* Words before a gap show a smaller lift (+0.26 and +0.23; the IT2a interval just touches 0). Beside only; no gate.
* Line starts on the pages that hold a restart remain well above restarts. The pooled restart value is therefore not the line-start value: restarts carry less of the lead-in.
* The old 0/1 rest-is-a-word measure on the same strata: +0.101 (ZL3b) and +0.147 (IT2a), intervals above 0.
* Post hoc parts of the strata are in `tables.md`: `ch` +0.72 and +0.67, `sh` +0.71 and +0.87; f(chR) 20+ and under 20 both above 0 in A+B in both readings. B alone has 9 to 15 units in each part and holds 0 everywhere.

## What the call can and cannot say

The rule asked whether restarts match mid-line words (margin) or show the commoner rest (start). They show it, so the lead-in is not tied to the margin alone. Because restarts are mostly A and the plants draw from the mixed pool, the pooled interval overstates the evidence for the start reading in B; A is the language where it is supported.

## What ran

| Step | Exit |
|---|---|
| `t778_run.sh fixture` and eight mutations (lowgate, nostrat, nolen, noleave, dflip, gateb, swapplant, adjacent; each fails the fixture as it must) | 0 and failing |
| `t778_run.sh count` | 0 |
| `t778_run.sh gate ZL3b / IT2a` | 0, 0 |
| `t778_run.sh score ZL3b / IT2a`, `beside ZL3b / IT2a` | 0, 0, 0, 0 |
| `t778_run.sh report`, `t778_graph.py` | 0, 0 |

Files: `plan.md`, `tables.md`, `count.json`, `gate_*.json`, `score_*.json`, `beside_*.json`, `*.log`, `t778.svg`; code in `scripts/t778_restart.py`, `t778_run.sh`, `t778_graph.py`.

## Recommended tasks

1. Rerun T776 and T778 with the mid-line pool and f(R) counted within the unit's own language, to remove the language mix from the pooled call.
2. Split restarts by the stem before the gap (the plant stems T343 lists), to see whether the lift depends on what was drawn.
3. Compare restarts with line starts on the same page pair by pair, since the gap between +0.7 and +1.3 may be a few stem types.
