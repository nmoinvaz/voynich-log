# T540 plan: where do the Voynich's slot-regular one-off words split into two common words?

Written before any scoring (issue #156).

## Hypothesis

A 15th-century scribe who sometimes wrote two words with no space between them would join a word that lacks its ending to one that
lacks its start. If so, the joins of the Voynich's regular one-off words should sit at one fixed slot boundary of Zattera's 12-slot
grammar (T463), not spread over the word.

## Data and measure

- ZL3b, Currier A and B (`scorecard.structure`, as T529). Words are glyph tuples; a cut lies between two tuple elements (T252 `joins`).
- Hapax = a type used once in the section (all tokens). Common = a type used >= 5 times in the section (all tokens).
- Population: hapax that T463's `classify_word` calls regular (R) and that have >= 1 cut with both parts common. 776 A, 1,161 B regular hapax
  in T529; about 37% / 41% of them split.
- Slot of each glyph: T463's left-to-right walk over the 12 slots on the whole word (`eva_to_slot`, then slots consumed in order),
  so a glyph's slot is its slot in the whole hapax, not in isolation. `ee`, `eee`, `ii`, `iii` are one slot glyph (E, B, J, U) spread over
  several tuple elements; all their elements share its slot, and a cut inside them is kept and labelled "inside one slot glyph".
- Boundary of a cut = (slot of the last glyph of part 1, slot of the first glyph of part 2).
- A word with k valid cuts gives each cut weight 1/k, so each split hapax weighs 1.
- Share(boundary) = summed weight / number of split hapax.

## Controls, run first (output kept even if they fail)

1. T463/T518 classifier on the Voynich: regular tokens / types A 80.8 / 50.4, B 85.0 / 49.6.
2. T529 numbers reproduced: split share of all hapax A 33.2, B 41.2; of regular hapax A 36.6, B 40.9; regular hapax 776 / 1,161.
3. Slot map: my per-glyph slot string equals `eva_to_slot` on every regular hapax, and the walk consumes every regular word with no remainder.
4. Planted positive control: add 450 synthetic hapax types to the real word list, each a join of two common types whose joined word is
   regular and has one fixed boundary pair (the pair ranked fifth by number of unused joins, chosen so it is unlikely to be the natural top). The pipeline must return that pair as the top boundary
   with share >= 50% and p < .01 in both sections. Planted types are new types used once, so the common set is unchanged.
5. Planted negative control: the same 450 joins, but of random common pairs whose join is regular, any boundary. No boundary may reach 50%.
6. Null machinery sanity: the null's own max share (below) is reported beside the observed one.

If 1 to 5 fail, the verdict is control-failed and the Voynich is not scored.

## Null and test

- Null: every split hapax is replaced by the same hapax with one cut drawn uniformly among all its glyph boundaries (the allowed
  positions), weight 1. 10,000 draws per section; each draw gives the max boundary share.
- Observed statistic: max boundary share. p = share of null draws whose max share >= observed (add-one). Also p for the specific
  boundary that is modal in both sections, against the null's share at that boundary.
- Reported: full boundary distribution (top 12 pairs), marginal distribution of the last slot of part 1 and of the first slot of part 2,
  the null's expected share beside each.

## Decision rule (from the issue)

- Favored: the same boundary is the top one in A and in B, takes >= 50% of splits in each, and p < .01 against the null in each.
- Refuted: no boundary exceeds 25% in A and none in B.
- Otherwise undecided. "Same boundary" is the same (slot, slot) pair; a different pair as top in the two sections cannot be favored.

## What would favor it over the strongest alternative

Strongest alternative: concentration comes only from which slots common words occupy (common words are short and begin and end in a few
slots), so any join of two common words, however made, lands at the same boundary. The rule's null does not separate these. To read a
favored result, exploratory: the boundary distribution of all regular concatenations of two common types (every u+v that is a regular word,
type-weighted), the "random join" model. A favored outcome that matches this distribution is reported as "favored, not specific".

## What would refute it

Splits spread over several boundaries, none above 25% in either section.

## Exploratory (labeled; decides nothing)

- Random-join model above.
- Split of the table by word length band (3-5, 6-7, 8+ glyphs) and by cuts that are the only valid cut of the hapax.
- Distribution with "inside one slot glyph" cuts dropped.

## Revision of control 4 (made after the first control run failed, before the Voynich was scored)

The first run (`controls_v1_failed.md`) planted only 238 (A) and 272 (B) joins, all that exist at the fifth-ranked boundary. With 284 and
475 real splits, the most a planted boundary can take is 238/522 = 45.6% (A) and 272/747 = 36.4% (B), so ">= 50%" was unreachable by
design, not by a pipeline fault (A returned 46.0%, B 33.5%). Revised criterion: the planted pair is the top boundary, p < .01 against the
null, and its share is >= 85% of n_planted / (n_planted + n_real_splits). The 450 cap and control 5 are unchanged. The Voynich rule is unchanged.
