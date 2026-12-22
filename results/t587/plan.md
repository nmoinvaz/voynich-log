# T587 plan (issue #203)

Question: can the T580 cipher be read when its tables and plaintext are hidden from the solver? The Voynich is never run here.

Fixed before any solve. The rule below is the issue's, unchanged.

## Texts

| Text | Generator | Records |
|---|---|---|
| T580 B seed 900 | `make(.25, "B", .05, 900)` of `t580_soft_cap_run_on.py` | `t580_B_units.jsonl` |
| T535 B seed 610 | `generate(("full", "B", 610))` of `t535_combined_edge.py` | `t535_B_units.jsonl` |

`scripts/t587_gen.py` imports the generators without editing them and wraps the plaintext units list and the scribe's `word` call. Each written word is logged with its units: `[role, glyph string, letter]`. Roles: U whole one-letter word, P prefix, S suffix, B two-letter entry whose halves meet inside a glyph (letters are the two-letter string; none occur). Results are in `controls.md`: both regenerated texts equal the stored files byte for byte, or the run stops.

The first 23,000 words are solved, in pages of 250 (T535 has 22,996 words).

## Adapter and how letters are counted

`scripts/t587_adapter.py` turns records into `(tpages, truth)`, the form `t420_naibbe_oracle.parse` returns: words as tuples of `(role, glyph string)`, and one true letter string per unit, in text order. `t423_halves_solve.naibbe_job`'s scoring then applies unchanged.

Check: records built from Greshko's Naibbe tables by a separate implementation of the same first-fit analysis rule, passed through the adapter, must equal `O.parse(repo)[:2]`. This validates the conversion, not the parse. A mismatch stops the run.

A pen lift inside an entry splits one entry over two written words: the prefix is a unit with its letter in one word, the suffix a unit with its letter in the next. The two are scored separately. A unit counts only if its own written word's blind split equals that word's true split and the solved letter equals the true letter (j=i, v=u). Accuracy is hits over all units of the 23,000 words, as in `naibbe_job`. A word's split is its list of unit glyph strings, as in `naibbe_job`. A word that holds a lone suffix or prefix is one unit; it matches when the blind word is the same glyph string, whatever the blind role label.

## Arms

Per text, 3 seeds (0, 1, 2), order 5 (`VOYNICH_ORDER=5`), `VOYNICH_INIT_NOISE=0.001`, 1,000,000 moves x 128 restarts (T538's budget), Latin Bible letter model, Rust solver, 6 workers at `nice -n 10`.

| Arm | Units given to the solver |
|---|---|
| true | the true units (role, glyph string); only letters are solved |
| mdl | words split blind by T423's greedy MDL segmenter |
| closer | words split blind by T423's closer segmenter |
| crib10, crib50, crib100 | the better blind segmenter's units; for the k commonest written word types the letters of their units are fixed |

Better blind segmenter: the one with the higher median accuracy over the 3 seeds on that text; a tie goes to mdl. It is chosen per text. Crib arms reuse the segmentation of the same seed.

Crib: the k commonest word types (by token count, ties by glyph string) of the 23,000 words. For each token of those types whose blind split equals the true split, each of its blind units is given the true letter. A unit type takes the most common letter over those tokens (ties by letter). Letters outside the model's alphabet are not fixed. Each fixed unit type is fixed as T354 did (`fixed={type: letter}`). Tokens of fixed unit types are excluded from both the hits and the denominator, so accuracy is on letters the solver had to find. The share of letters given is reported.

36 solves: 6 arms x 2 texts x 3 seeds. Phase 1 is true, mdl and closer (18 solves); phase 2 is the cribs (18 solves).

## Rule (the issue's)

| Verdict | Condition |
|---|---|
| Decodable blind | T580 B blind median (better segmenter) >= .60 |
| Crib needed | T580 B blind median < .15 and the 100-type crib median >= .60 |
| Out of reach for this solver | T580 B true-units median < .60 |
| Undecided | otherwise |

T535 is reported beside it and does not decide. The result tables hold accuracy per arm, text and seed, plus medians, and the first 400 solved letters of the best and worst runs.

## Stops

A regenerated text differs from the stored one, the adapter check fails, or a solve exits non-zero.

## Deviation

The main checkout `~/Source/voynich-log` is on another run's branch, so this run works in the worktree `~/Source/voynich-log-i16` on `runs/i203-t587` from origin/main.

## Added before the first solve

- Precedence: the verdict is the first condition met in the rule table's order (decodable blind, crib needed, out of reach). The report lists any others also met. None met gives undecided.
- Best and worst runs are chosen over all arms of a text. Each shows the solved letters and the true letters at the same positions.
- A smoke run at 20,000 moves x 2 restarts checked every arm's code path and the report. Its numbers are discarded.
- Run: `scripts/t587_run.sh` runs the blind phase, then the crib phase (which picks the better segmenter from the blind phase), then the report. Output in `results/t587/` (`solve.jsonl`, logs).
