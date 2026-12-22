# T529 plan: do the Voynich's slot-irregular words split into two common words?

Written before any scoring (issue #145).

## Hypothesis

A scribe who now and then writes two words with no space between them makes a joined word that is rare and does not fit Zattera's 12 slots. T526 showed this in the cipher: raising the joining rate f moves types out of the slot-regular class.
If the Voynich's irregular types arose the same way, they should be the ones that split into two common words. Its slot-irregular types (separable and unseparable) should split far more often than its slot-regular types, as the cipher's do.

## Measure

- Type: a distinct glyph-tuple word. Hapax types are types used once in the whole section (all tokens, readable or not).
- Class: T463's classifier on `eva_to_slot`: R regular, S separable, U unseparable. Words the slot converter cannot read are left out of both groups.
- Split (T252 `joins`): a hapax type splits if some glyph-boundary cut gives two parts that are each types used 5+ times in the same text. The common set is built from the whole text.
- Share(group) = hapax types of the group that split / hapax types of the group.
- Ratio = Share(S+U) / Share(R). Also reported: S and U alone.
- Texts: Voynich A and B (ZL3b via `SC.structure`); cipher texts cut to the Voynich section's token count: T526 f .15 seed 570 (A, B) and T524 seeds 550 to 554 (A, B).

## Controls, run first

1. T518/T526 classifier on the Voynich: A 80.8 / 50.4, B 85.0 / 49.6 (regular tokens / types, one decimal).
2. T252 split share on the Voynich hapax types: A 33.2%, B 41.2%.
3. T526's saved f .15 seed 570 texts reproduce T526's split values for those seeds (A 28.05, B 37.52; tolerance .01) and slot type shares (A 43.73, B 35.71; tolerance .01).
4. Positive control for the premise: the cipher at f .15 (T524 seeds, T526 seed 570) must have ratio >= 2 in both sections. If it does not, the rule's premise ("as the cipher's do") fails and the Voynich is not scored.
5. Negative control (regenerated, since T526 did not save f 0 texts): cipher at f 0, s 2, seed 570, A and B, same generator. Reported beside the others. If its ratio is also >= 2, the measure does not tell run-together words from other sources of irregularity; the verdict then reads "favored, not specific".
6. Shuffle null: within each Voynich section, the irregular/regular labels of hapax types are permuted (2,000 times); the observed ratio is compared. Tests whether the ratio exceeds what labels unrelated to splitting give (ratio about 1).

If 1 to 4 fail, the verdict is control-failed and the Voynich is not scored.

## Decision rule (from the issue)

- Favored: the Voynich's ratio is >= 2 in both A and B.
- Refuted: the ratio is < 1.25 in both.
- Otherwise: undecided.

A section's ratio is undefined if the group has fewer than 30 hapax types; then abstain.

## What would favor it over the strongest alternative

Strongest alternative: irregular types split more often just because they are longer (more cut points) or because common short words make chance splits easy (T267). The favored outcome is read against the length-stratified ratios (exploratory, below) and the f 0 cipher. A ratio >= 2 that disappears at fixed length is flagged.

## What would refute it

Ratio < 1.25 in both sections: irregular Voynich types split no more than regular ones do, so run-together words are not what makes them irregular.

## Exploratory (labeled; not in the rule)

- Ratio inside length bands of 4 to 5, 6 to 7, 8+ glyphs.
- Cipher seeds individually and the range.
- Shares by the S and U groups separately.
