# T597 plan: let the letter model choose where our own cipher's words split

Question: T587 read T580 B at .990 with the true splits and .132 blind (mdl splits, 69% of words right). Does a loop that alternates between solving letters and re-splitting each word type, keeping the split the current key reads as better Latin, recover T580 B's plaintext? Never run on the Voynich.

Code: `scripts/t597_loop.py` (phases `control`, `main`, `report`) and `scripts/t597_run.sh`. It imports T587's adapter and solve path (`t587_adapter`, T423's `segment`, `naibbe_job` inputs) and edits none of them. Solver: T347 Rust, order 5, Latin Bible letter model, init noise 0.001, 1,000,000 moves x 128 restarts (T538's budget), units seen 5+ times.

## The loop

State: one split per word type (a word type is a distinct glyph tuple; glyphs are T423's `cth|ckh|cph|cfh|ch|sh|[a-z]`). Splits are shared by every token of the type. Round 0 solves the start splits. Round r (r >= 1):

1. Take the key K from round r-1's solve: a letter for every unit type (role, glyph string) seen 5+ times in the current splits.
2. Re-split every word type once (below), giving new splits.
3. Solve the new splits from scratch (see budget).

Scoring per round, as T587: split match = share of word tokens whose split equals the true split; accuracy = letters right in correctly split words over all true letters (j=i, v=u).

## Candidate splits per word type

- whole: one unit (W, whole word).
- cut k: a prefix (P, glyphs[:k]) and a suffix (S, glyphs[k:]) for each glyph cut k, kept only if both units are in the current inventory.

Inventory = the unit types that have a letter in K at the start of the sweep (seen 5+ times under the splits that were solved). It does not change during a sweep. It is rebuilt after every solve from the new splits: units that lose tokens drop out when they fall below 5, units that gain tokens enter when they reach 5. Starts: the true start takes each word type's commonest true split by glyph string (roles ignored): one part is `W`, two parts are `P` + `S`, and a type whose true split has three or more parts (350 `PSP`, 33 `SPS` tokens, 1.7% of T580 B's words) is `W`, since a candidate has at most one cut. T580 B also has 4.6% lone `S`, 2.3% lone `P` and 1.7% `UP`/`SP`/`SU` words; all are read by glyph string, as T587 scored them. Types whose current split is not among their candidates (a unit fell out of the inventory) are re-split too and count as re-split.

## Likelihood used to choose a split

A candidate is scored as the corpus would be written under it: the letter model plus the cost of writing each unit given its letter. Types are visited once each in random order. After each choice the decoded letters of its tokens and the unit counts are updated, so later types see the new neighbors.

score(candidate) = LM + UNIT.

- LM: for every token of the type, the order-5 log probability of the candidate's letters and of the next 4 letters after them, each given its 4 preceding letters, taken from the current decoding of the neighbors. A term is skipped when a letter in its window is unknown (a unit outside K).
- UNIT: for each unit u with letter l, the Dirichlet-multinomial log probability of writing u f times (f = tokens of the type), `sum_{j<f} log((n_u + .5 + j) / (n_l + .5 (h_l + 1) + j))`. n_u and n_l are unit and letter counts with this type's tokens left out; h_l is the number of keyed units with letter l. This charges for the extra unit of a cut and for a whole-word unit that is new.
- A whole-word unit not in K has no letter. It gets the letter that maximizes LM + UNIT, with n_u = 0, and pays LEX: a new unit's glyph string must be written once, `(len(string) + 1) ln(V + 1) + ln 2` nats with V the number of distinct glyphs (T423's `seg_mdl` lexicon cost in nats). Units of a cut are in the inventory and pay no LEX. If chosen it joins the key for the rest of the sweep.

Amendment before any solve: LEX was added after a sweep-only smoke test (no solver run), which used a key built from the true letters. Without LEX the free whole-word letter beat the keyed cut for 1,117 of 2,839 true-split types, mostly rare ones. With LEX the sweep from the true splits changed 538 of 3,672 types, almost all rare types whose units are not in the inventory.

Highest score wins; ties go to the current split, then to whole.

## Stop rule

Stop after round r when the round re-split at most 1% of the word types, or when r = 8. The last round's solve is the result (not the best round). Round 0 is not a re-split round. The controls must stop by the rule within 8 rounds; the main run is also capped at 8.

## Per-round solve budget

1,000,000 moves x 128 restarts, the same as T538, every round. The Rust solver takes no start key, so each round solves from scratch (its own greedy start with init noise 0.001): later rounds do not start from the previous key. The previous key is used only to re-split.

## Seeds

- Round 0 of the main run and of both controls reuses the earlier tasks' random streams, so it reproduces them: T580 B seed 900 mdl start `Random("587-t580-seg-mdl-S")` and solver `Random("587-t580-mdl-S")` for S in 0, 1, 2 (T587 got .126, .138, .132 and split .690); Naibbe `Random("423-mdl-0")` for both segmenting and solving (T538 range .90-.91).
- Round r >= 1 solver: `Random("597-<run>-r<r>")`. Re-split order: `Random("597-<run>-order-r<r>")`.

## Controls (before the main run; either failing stops the task and is reported)

| Control | Start | Seeds | Pass |
|---|---|---|---|
| T580 B seed 900 | true splits | 1 (seed 0) | final accuracy >= .95 |
| Greshko's Naibbe text (T423's naibbe input, `O.parse`) | mdl | 1 (seed 0) | final accuracy >= .85 |

Also stop if a control does not meet the stop rule within 8 rounds, or if any solve exits non-zero. Report the log tail.

## Main run

T580 B seed 900, mdl start, seeds 0, 1, 2. Every seed and round is logged: split match, accuracy, number of word types re-split. Report in `t597.md`: all seed x round rows, the medians, and the first 400 solved letters of the best and worst runs beside the truth, as T587 shows them.

## Rule (fixed before running)

| Verdict | Condition |
|---|---|
| Favored | T580 median final accuracy >= .60 |
| Refuted | T580 median final accuracy <= .25 |
| Undecided | Otherwise |

Median is over the 3 seeds' final-round accuracy.
