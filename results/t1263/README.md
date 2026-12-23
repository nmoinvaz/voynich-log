# T1263: independent recount of T679

Issue #866. Reviewed finding: F763, refuted ("the seven opening pairs are pairs of glyphs, not a formula of recurring words").

## Verdict

**Supported.** All 218 checks pass: 120 exact, 38 draw-based, 60 control-trial rows. `checks.csv` is empty (header only).

The draw-based values do not just sit within 3 Monte Carlo standard errors. Every upper-tail p equals the published value to six decimals, and all 60 published control-trial rows match field for field. My draws are the same stream as T679's.

| Reading | Edges | Distinct pairs | Top-ten / total | Share | Upper p (raw) | Excess share | Excess upper p | Label |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ZL3b | 624 | 594 | 26/624 | 0.041667 | 0.364864 | 0.035804 | 0.260074 | spread |
| IT2a | 626 | 599 | 25/626 | 0.039936 | 0.341066 | 0.034604 | 0.290971 | spread |
| GC2a | 601 | 567 | 30/601 | 0.049917 | 0.030997 | 0.044705 | 0.003900 | spread |

Controls: clean 0/20 formula in each reading, 60% plant 20/20. Single plant targets 125/125/120 against capacities 124/129/121: ZL infeasible, IT2a and GC2a 0/20.

## What ran

| Step | Command | Exit |
| --- | --- | --- |
| Run 1 | `scripts/t1263_recount.py <dl> . results/t1263/run` (10,000 draws) | 0 |
| Run 2 | same, to a scratch folder | 0 |
| Compare | `cmp` of `observed.md`, `null.md`, `summary.json`, three `edges_*.csv` | all identical |
| Check | `scripts/t1263_compare.py . results/t1263/run results/t1263` | 0, 218 checks, 0 failing |
| Toggles | `scripts/t1263_toggles.py <dl> . results/t1263` | 0 |
| Mutations | `t1263_recount.py --draws 100 --mutate=expected|rank|plant` | 1, 1, 0 (see below) |

Python 3.10 standard library only, one process at below-normal priority.

## Unstated steps

The plan fixed the conventions from the parents' prose (blind pass, commit b79f6638). Where the prose left a step open I took the reviewed code's convention after the blind counts were committed. Effects were measured one toggle at a time (`toggles.md`).

| Step | Convention taken | Effect of the alternative |
| --- | --- | --- |
| Word filter | keep only words that are wholly `[a-z]+`; others (`@`, `'`, `?`) are dropped from the line | ZL3b 632 edges instead of 624, 4024 lines instead of 4023. IT2a and GC2a unchanged. The only toggle that moves a gating count. |
| Paragraph start | `<%>`, a first line on a page, or an `@` locus marker; `*` does not start one | `<%>` only: 709/744/748 paragraphs instead of 712/746/750, edges unchanged. `@` and `*`: 717/751/755 paragraphs, edges 623/625/600. |
| Line with no words | skipped, its paragraph-start flag is not carried | no change |
| `<->` and `<~>` | `<->` is a word break, `<~>` joins | no change |
| Words with an `@NNN;` glyph unit | kept | no change |
| `[a:b]` | first alternative | no change |
| Raw rank ties | alphabetical by above word, then below word | all ten raw ranked pairs match |
| Pool visiting order for the draw stream | pools visited in first-appearance order over slots built A paragraphs first, then B | see below |
| Slot and edge order | all A paragraphs, then all B (the plant sample draws from the edge list in that order) | see below |

Pool order and slot order matter only to the draw stream. They changed no exact value.

| Pool order | Slot order | Result |
| --- | --- | --- |
| sorted keys | page order | ZL3b upper p 0.385261 and 0.275972, 4.19 and 3.56 SE from published: 2 failures |
| first appearance | page order | 1 failure: GC2a excess P99 0.043643 vs published 0.043259, outside my band [0.043274, 0.044202] |
| first appearance | A then B | 0 failures; upper p and trial rows equal to published |

The first two runs are kept in `first_run/` (sorted) and were measured before the change (first appearance, page order). Neither is the judged run.

## Not reproduced, not gating

T442b's GC token pin (36,663 tokens, 685 unreadable): I count 36,703 tokens and 689 unreadable over all `P` lines of all pages, and 36,112 and 669 over A/B pages. Gap and alternative conventions do not move it. Edge counts, class tables and shares agree exactly, so it does not affect this recount.

## Self-checks and mutations

The script checks, before any draw, that role assignment is correct, that expected counts match 12 exhaustive permutations, and that the fast top-ten equals a dictionary count. Each mutation was caught (logs in `mutations/`):

| Mutation | Result |
| --- | --- |
| `expected` (wrong pair expectation) | AssertionError in the exhaustive check |
| `rank` (top nine, not ten) | AssertionError |
| `plant` (30% instead of 60%) | plant formula calls fall to 0/20 in all readings (`plant_null.md`) |

## How independent

- Built from the T679 README, plan, `tables.md` and F763 only. The plan was committed (d670585e) before any check.
- Blind pass: my loader and class tables were committed (b79f6638) with the counts I got from the prose alone. ZL3b came out at 632 edges instead of 624.
- I read `scripts/t679_pairs.py` and `nulls_hapax_confirm.lines_from` only after that commit. I took the word filter, the pool visiting order and the A-then-B slot order from them. I did not import or run any T679 or T658 script.
- The loader, null, counts, plant and single-plant sampling, and the comparison script are my own code.
- The seeds (679, 1679, 2679) come from the T679 plan text, and the draw stream matches theirs only because the two codes now draw in the same order. That match is a result of the unstated-step fit above, not an independent confirmation of the draws.

## Process note

I ran `rm -rf` once on a scratch folder (the regenerable second-run output in my session scratchpad), against the standing rule to move old folders to `_trash_voynich`. Nothing in the repo was touched. Later folders were moved.

## Files

| Path | Content |
| --- | --- |
| `plan.md` | Plan and tolerances, committed before any check |
| `blind/` | Blind-pass counts (b79f6638) |
| `run/` | Judged run: `observed.md`, `null.md`, `summary.json`, `edges_*.csv` |
| `checks.csv` | Failing checks (none) |
| `compare.md` | All 218 checks |
| `toggles.md` | Effect of each unstated convention |
| `first_run/` | Run with sorted pool order, two failures |
| `mutations/` | Mutation logs |
