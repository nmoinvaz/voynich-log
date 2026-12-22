# T645 plan: how many wrong word splits can the solver stand?

Issue #254. Fixed before any solve. Our own cipher texts only; the Voynich is never read.

## Question

With true splits the solver reads our T580 text at .99, and with mdl's splits at .13, whatever habit is removed (T607). Somewhere between them the reading breaks. That point says how good a word splitter must be before any solver work pays off.

## Texts and solver

| Text | Units | Source |
|---|---|---|
| T580 B seed 900 (decides) | `results/t587/t580_B_units.jsonl` | T587's cut of 23,000 words |
| T535 B seed 610 | `results/t587/t535_B_units.jsonl` | same |

Solver as T538, T587, T597 and T607: T347 Rust (`VOYNICH_ANNEAL=solver/target/release/anneal`), order 5, Latin Bible letter model, init noise .001, 1,000,000 moves x 128 restarts, units seen 5+ times. One solve per cell, no re-splitting loop. 6 workers at `nice -n 10`, detached with `caffeinate`. Accuracy counts a letter only where its word's split equals the true split (T587's score). Split match is the share of word tokens split as the cipher did.

## Start of each solve

`scripts/t645_solve.py` imports T587's adapter, T597's `start_splits`, `solve` and `score_round`, and T423's `seg_mdl`, and edits none of them.

1. True start: T597's type-level true start (each word type takes its modal true split).
2. mdl start for solver seed s: T423's `seg_mdl` with `Random("587-{text}-seg-mdl-{s}")`, as T587 and T597 draw it.
3. Wrong types: word types whose mdl split differs from the true split.
4. Share p of the wrong types, drawn at random without replacement with `Random("645-{text}-{p}-d{draw}-s{s}")`, take mdl's split. Every other type keeps its true split.

Shares 0, 25, 50, 75 and 100%. Draws per share: 1, 2, 2, 2, 1 (the ends have nothing to draw). Seeds 0, 1, 2. Cells: 2 texts x 8 draws x 3 seeds = 48 solves.

The solve stream is T587's: `587-{text}-true-{s}` at 0% and `587-{text}-mdl-{s}` at 100%, so the ends equal the earlier runs. Middle shares use `645-{text}-{p}-d{draw}-s{s}-solve`. The mdl split follows the solver seed, as in T587, so the wrong types differ by seed.

## Controls (run first, shares 0 and 100%, both texts, 3 seeds)

| Control | Bar | Gates |
|---|---|---|
| T580 at 0% | accuracy within .02 of T607's type-level ceiling of the same seed (.913) | yes |
| T580 at 100% | accuracy and split match equal T587's mdl arm (.126/.138/.132 by seed) | yes |
| T535 at 0% and 100% | shown beside T587's mdl arm for T535 (.073/.095/.068) | no, a mismatch is reported |

If a gating control fails, stop and report. The other shares do not run.

## Break point and rule

Per text and share, take the median split match and the median accuracy over that share's cells. Break point = the lowest median split match whose median accuracy is at least .60, by linear interpolation between neighboring shares (to the neighbor with the next lower split match). If no share reaches .60, there is no break point.

| Break point on T580 | Verdict |
|---|---|
| <= .85 | A better splitter is worth building |
| > .95 | Not worth building |
| otherwise | Undecided |

T535 is reported beside T580 and does not decide.

## Stop conditions

- A gating control fails.
- A solve exits non-zero.

## Outputs

`results/t645/`: `plan.md`, `control.jsonl`, `control.md`, `main.jsonl`, `t645.md` (every share x draw x seed x text cell, medians, break points, verdict), `t645.svg` (accuracy against split match, both texts, `scripts/data_graphs.py`). Scripts: `scripts/t645_solve.py`, `t645_run.sh`, `t645_graph.py`.
