# T610 plan (issue #226)

Question: does keeping wrong word splits from steering the key let the solver read our own cipher blind? T580 B seed 900 reads .990 with true splits and .132 with mdl splits (T587, F666). The Voynich is never run here.

Committed before the first solve. The rule below is the issue's, unchanged.

## Texts and seeds

| Text | Units | Decides |
|---|---|---|
| T580 B seed 900 | `results/t587/t580_B_units.jsonl`, first 23,000 words | yes |
| T535 B seed 610 | `results/t587/t535_B_units.jsonl`, first 23,000 words | no |
| Naibbe | `t420_naibbe_oracle.parse` | no |

Solver seeds 0, 1, 2. The mdl segmentation and the solver stream reuse T587's mdl arm (`587-<text>-seg-mdl-<seed>`, `587-<text>-mdl-<seed>`), so each arm pairs with that run. 1,000,000 moves x 128 restarts, order 5, Latin Bible model, init noise 0.001, units as (role, glyph string).

## Sure splits

A word type's split is its list of unit glyph strings. Issue rule: sure when identical under mdl (the seed's segmentation), under closer, and under 5 more mdl runs (`610-<text>-sure-0..4`).

### Amendment 1 (coordinator's choice, before any solve)

**Sure means identical under the 6 mdl runs. `closer` is dropped.**

Reason: `closer` splits only 27% of T580's words as the cipher did, so it vetoes most mdl splits. Under the issue's rule only 17% of word tokens are sure (T535 16%) and 0.1-0.4% of 5-letter windows stay whole in arms a, b and c. The key would be fit on letter shares alone, and every arm would fail by construction. Under the 6 mdl runs 89% of T580's word tokens are sure (T535 87%) and 46-66% of windows stay whole. The limit of the new rule: a sure split is right only .739 of the time, against .690 over all words. `precheck.md` has both rules for every text and arm (mdl seed 0, segmentation only, no solve).

## Unknown units

The solver already treats any id < 0 as an unknown letter: no letter, nothing in the letter shares, and no letter-model term until a full window of known letters follows. So (b) needs no solver change beyond the header comment. -1 stays a rare unit, -2 is a doubtful one. A unit's count m is its number of tokens (a count of word types would mark every whole-word unit doubtful).

## Arms

| Arm | Fit stream | Keyed units |
|---|---|---|
| a | every unit of a word that is not sure is -2 | 5+ tokens among the rest |
| b3, b10 | a unit is -2 if it has fewer than m tokens in the text, or occurs in no sure word | all others; m replaces the 5-token minimum |
| c3, c10 | a unit is -2 if its word is not sure, or it has fewer than m tokens in the text | all others; m replaces the 5-token minimum |
| oracle (beside, decides nothing) | as a, but "sure" means this token's mdl split equals its true split | 5+ tokens among the rest |

Unsure words stay in the stream as -2, so no window bridges a removed word.

**Read:** one lookup of the fit key over every word (score mode). A unit with a letter in the key gets it, in sure and unsure words alike. A unit with none is unread and counts as wrong. There is no second solve.

References: T587's true, mdl and crib-100 rows for T580 and T535. mdl is rerun on all three texts for its ceiling, and true on Naibbe.

## Logged per text, arm and seed

- Share of word tokens used to fit the key: words whose every unit has a letter in the fit stream. Also the share of sure tokens, of fit units and of whole windows.
- Split match on those tokens and on all.
- Accuracy on those tokens and on all. A letter counts only where its word's split equals the true split (T587's metric).
- Type-level ceiling: the accuracy of the best possible key over the same splits and keyed units (each unit takes its most common true letter). The split ceiling (letters in rightly split words) beside it.

## Controls (first; any failure stops the task)

| Control | Pass |
|---|---|
| Score mode on a small stream: ids -1 and -2, both binaries | same output, equal to a sum over fully known windows |
| T587's mdl seed 0 input for T580 (no -2 ids), full budget | new binary's stdout is byte-identical to `anneal.base`'s |
| T580 true splits, new binary, seed 0 | accuracy >= .98 |
| T580 mdl blind, new binary, seed 0 | .126, as T587 |

## Rule (the issue's, fixed before running; T580 B decides)

Arms a, b3, b10, c3, c10. Median over seeds of accuracy on all words.

| Verdict | Condition |
|---|---|
| Favored | some arm >= .60 |
| Partial | best arm >= .30 |
| Refuted | every arm < .20 |
| Undecided | otherwise |

## Stops

A control fails, a solve exits non-zero, or an arm cannot be set as stated.
