# T618 plan (issue #234)

Question: does the solver read our own cipher blind if each word type's split can move inside the anneal? With mdl's splits fixed, no key reads T580 B past about .60 (F731). The solver reads it once about 88% of word tokens are split right (F728). The Voynich is never run here.

Committed before the first solve.

## Rule (the issue's, unchanged)

Favored if the blind median on T580 B reaches >= .60. Refuted if it is no better than T610's best arm (.149) + .05. Else undecided.

With two arms: favored if either arm's median on T580 B is >= .60, refuted if both are <= .199.

## Texts, seeds, budget

| Text | Units | Decides |
|---|---|---|
| T580 B seed 900 | `results/t587/t580_B_units.jsonl` | yes |
| T535 B seed 610 | `results/t587/t535_B_units.jsonl` | no |

Solver seeds 0, 1, 2. The mdl segmentation and the solver seed are T587's (`587-<text>-seg-mdl-<seed>`, `587-<text>-mdl-<seed>`), so each cell pairs with a T587 mdl run. 128 restarts x 1,000,000 moves, order 5, Latin Bible model, init noise 0.001.

## Candidate splits

A unit is a (role, glyph string): whole word, prefix or suffix. The unit inventory is mdl's: units with 5+ tokens in the mdl segmentation. A word type's candidates are its mdl split, then every other split into one whole unit or a prefix and a suffix whose units are all in the inventory.

A word type whose mdl split has a unit outside the inventory keeps that split. A split move never trades an unknown letter for a known one, since an unknown letter costs nothing.

## How the lattice is scored

The solver's objective, plus the cost of choosing the units:

    J = LM - sum_c m_c ln(m_c / (M q_c)) + sum_u n_u ln(n_u / M)

LM is the letter-model sum over full windows. m_c counts letter c, n_u counts unit u, M = sum m = sum n is the number of keyed letters, and q is the language's letter share. All of M, m and n change with the splits.

With one split per type the last term and M are constants, so the key search is the base solver's. Without that term a longer split pays for each extra letter in LM, but nothing rewards reusing common units.

## How a split may change

- Each restart starts from the mdl splits.
- Each of the 1,000,000 moves is a split move with probability 0.1, else a key move. So the split moves come out of the budget, not on top of it.
- A split move draws one word type that has 2+ candidates, uniformly, then one of its other candidates, uniformly. Every token of the type changes together.
- It is accepted by the key moves' rule at the same temperature: always if J rises, else with probability exp(dJ / T).
- A key move changes one unit's letter under the current splits.
- The best state over all restarts keeps both the key and the splits.

The stream has fixed slots per word token, empty where the split is shorter. A window is the last 5 filled slots.

## Arms

| Arm | Fit | Reading |
|---|---|---|
| L | all words, lattice as above | each word with its split in the best state |
| L+a | T610 arm a: only sure words (mdl split identical under 6 mdl runs); every unit of the others is unknown and fixed. Lattice over the sure words, inventory = units with 5+ tokens among them | sure words with their split in the best state, the others with their mdl split |

A letter counts only where the word's final split equals the true split and the letter is right (T587's metric, over all true letters). Token split match is the share of word tokens whose final split equals the true split.

## Controls, before any arm

| Control | Pass |
|---|---|
| Lattice path with one split per type, T580 mdl seed 0 | stdout byte for byte equal to origin/main's binary on the same cell |
| New binary with the option off, same input | stdout byte for byte equal |
| Lattice path with the true splits, T580 seed 0 | accuracy >= .98 |
| T580 mdl seed 0 | .126, as T587 |

The choice line that carries the splits is printed only when some type has 2+ candidates.

Every arm solve is also checked by recomputing its score in Python from the returned key and splits. It must match to 1e-8. That tests the split moves' bookkeeping, which the byte controls cannot reach.

## Stop conditions

- The byte-identity control fails: stop and report.
- A lattice solve takes over 10 times the base's time on the same cell: stop after the controls and report the rate.

## Seen before this plan

Two checks ran first, with no solve. Both used the truth, and nothing from them enters a solve.

How often the true split is among the candidates (mdl seed 0, word tokens):

| Text | mdl split right | True split reachable |
|---|---:|---:|
| T580 | .690 | .920 |
| T535 | .724 | .890 |

With a key built from the truth (each unit's commonest true letter, the rest filled greedily), splits chosen greedily from mdl's:

| Text | Split match, mdl → greedy J | Accuracy, mdl → greedy J | Splits set to truth where reachable |
|---|---|---|---:|
| T580 | .690 → .881 | .562 → .819 | .916 / .866 |
| T535 | .724 → .865 | .609 → .779 | .888 / .806 |

So the objective can move mdl's splits toward the truth once the key is right. The arms test whether key and splits get there together from nothing.

A second objective, the pure channel likelihood (no letter-share term), got closer on the same check (T580 .913 / .863). It is not used: it changes the key search even with fixed splits, so it could not pass the byte-identity control.

## What could mislead

- With a wrong key, LM prefers fewer letters, so early splits may collapse to whole words and the key may settle on that.
- Only 409 of T580's 781 inventory units have a true letter. The rest are mdl's mistakes and can still be chosen.
- The ceiling is .92 on T580, not far above the .88 the solver needs.
