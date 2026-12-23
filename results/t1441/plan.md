# T1441 plan: T063 with stable shuffle means under the current reader

Written and pushed before any count of this task.

## Question

Does T063's "undecided" call hold under the current reader once both per-page excesses are stable?

## Hypothesis (issue #1044)

With each page's neighbor-relative excess and edge MI excess averaged over 1,000 shuffles instead of
5, and the committed reader (brace letters kept), T063's rho over pages of 150 words or more stays
between .1 and .3 in absolute value or misses p < .01 in A or B, so T063's undecided call holds.

## Rule (word for word, fixed before running)

> Keep T063's rule: one process if Spearman rho > .3 with p < .01 in both A and B; independent if
> |rho| < .1 in both; else undecided. Each per-page excess is the mean over 1,000 shuffles;
> 2,000-draw permutation p. Run it twice with disjoint seed sets: the run passes if both give rho
> within .02 in A and in B, else it fails and no call is made. Report A and B pages, rho and p for
> both seed sets and for the logged reader beside them. Exploratory follow-up of a recount, reusing
> T1424's own code; Python standard library only; label anything chosen after seeing results as
> exploratory.

## Seed sets

| Set | Shuffle seeds per page | Permutation seed |
|---|---|---:|
| 1 | 0 to 999 | 0 |
| 2 | 1000 to 1999 | 1000 |

A shuffle is `random.Random(s).sample(page words)`. Both excesses of a page share it, as in T063.

## Pass condition

|rho of set 1 - rho of set 2| <= .02 in A and in B, on unrounded values, under the current reader.
If it fails in either group, no call is made. If it passes and the two sets give different calls,
no call is made either.

## Choices

- Judged reader: `scripts/vx.py` as committed, imported.
- Beside it: the logged reader, T1424's own loader with letters inside `{}` deleted. It does not
  decide the pass or the call.
- The rest follows T1424's judged conventions: pages of 150 words or more; a word within edit
  distance 1 (EVA letters) among the 10 before it on the page; edge MI over consecutive words of the
  page with ch, sh and benched gallows as one glyph; ordinal tie ranks in page order; two-sided
  p = (hits + 1) / 2001.
- The relative excess is ranked on exact fractions. Edge MI is floating point.

## Controls, run in the same chain

- T1424's loader with brace letters kept gives the same pages and words as `scripts/vx.py`.
- With shuffle seeds 0 to 4 and permutation seed 0, the logged reader gives T063's printed values
  (A 11 pages, -.48, .135; B 52, -.26, .060), and the current reader T1424's (A 10, -.13, .726;
  B 52, -.20, .157).

## Run

One process, below-normal priority, Python 3.10 standard library, `python -I -B`, started outside
the terminal. The chain runs the script twice and compares the outputs byte for byte. No decoding.
