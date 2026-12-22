# T506 plan: is T503's drift narrowing or replacement?

Written before any scoring. Exploratory diagnostic.

Not blind: `results/t503/quires.md` already shows the first-1,000 type counts of Voynich A, B and T503.

## Scribe's process in question

T503's scribe copies his sheet at each new quire and reaches for parts already common. If his drift is loss of parts
(narrowing), later quires hold fewer distinct words. If it is replacement, the word stock keeps its size while its
members change.

## Trait

Quires as `t487_sheet_revision.bounds` (a new quire starts where the header's quire changes). Only quires with at least
1,000 tokens count, each cut to its first 1,000, so quire size cannot drive either number. A has 6 such quires, B 3.

- **Fall**: Spearman rho between quire order and types in the first 1,000 tokens. Flag "falls" when the exact one-sided
  permutation p is under 0.05. As drift, the trait matches when the flag equals the Voynich's. With B's 3 quires the
  smallest p is 1/6, so B cannot fire: the fall trait abstains on B.
- **New share**: of a quire's types, the share absent from the previous counted quire; the mean over quires 2 onward.
  Band as the scorecard: within max(25% of the Voynich value, 0.03). B has only 2 pairs.

The share over whole quires, as the issue words it, is shown beside these and enters no rule.

## Texts

Voynich A and B; Timm poured as the scorecard does (one text, 10,832 words, so it stops short of B's layout); T467's
setting (no drift), T498 r 0.1 and T503 r 0.2, seeds 455-459.

## Controls, run before the Voynich

A narrowing sheet: at each new quire round(200 x 0.4) rows per column are overwritten by a row drawn at random from the
previous sheet's same column. Parts are lost and none is coined. Seeds 455-459, T467's walk.

- Fall: the narrowing text falls in at least 4 of 5 seeds, and T467 (no drift) in at most 1 of 5 (A).
- New share: the narrowing text is below T467's lowest seed in at least 4 of 5 seeds (A).

A trait whose control fails is reported and not scored on the Voynich.

## Inclusion rule (per trait, A layout)

The issue's example asks for the Voynich inside Timm's range. Timm is one saved text, so it has no range; T467's five
seeds are the non-narrowing reference instead.

A trait joins the scorecard only if its control passes, T503 misses it (against the Voynich) in at least 4 of 5 seeds,
and T467 matches it in at least 4 of 5. Timm and B are reported and decide nothing. If nothing separates, the trait
does not join. `scorecard.py` is not edited.

## Determinism

`PYTHONHASHSEED=0`, `python3 -P -s -B`.
