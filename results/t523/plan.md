# T523 plan: word signs judged against meaningless text

Written before any scoring run.

## Hypothesis

A scribe has a list of sign words: one shape for each common Latin word (heavily abbreviated Latin).
He reads the text, looks up each common word and writes its sign. Neighbor habits of the common
words then survive. If the Voynich is such a text, T491's matching score S for its top 30 words is
higher than meaningless writing habits of the same size reach.

## Score

T491's matcher imported unchanged: `profile`, `cut` and `match` (200 annealed starts of 20,000 swaps,
seed 491). References: the abbreviated Latin Bible and Pliny, laid out in Voynich A or B line lengths.
A cell is one size (A, B) against one reference.

## Null

Pooled S of four meaningless generators, 5 runs each (20 values per cell).

| Generator | Process | Runs and layout |
|---|---|---|
| Timm | copy an earlier word on the page and alter it | Timm's Java program built from source, seeds 19 (the archive text), 1-4; words cut into Voynich line lengths as in T491 |
| Sheet walk (T467) | move fingers on three columns of word parts | j .5, s .4, jump; seeds 455-459; its own lines |
| Common-weighted revisions (T503) | the same walk on sheets revised now and then | r .2; the saved texts, seeds 455-459 |
| Naibbe, random plaintext | pick a table by card, write each letter or pair | letters drawn iid from Latin Bible letter frequencies; random respacing 17/36, reuse off (as T461); seeds 455-459; cut into Voynich line lengths |

q99 and the 80% range (q10 to q90) are `numpy.quantile` over the 20 values, linear interpolation,
as T491 took its q99. The maximum is reported beside q99.

Checks before use: Timm seed 19 reproduces the archive text; the regenerated T467 texts equal the
saved ones. A failed check is reported and the run stops.

## Controls

1. Relabeled Latin Bible (T491's held-out slice, random word codes, matched to the Bible without the
   slice) has S above the Bible null's q99 at A and at B size.
2. Each generator, held out in turn, does not beat the other three: the median S of its 5 runs is not
   above the q99 of their 15 values, in all four cells. Single runs above q99 are counted and reported.

If either control fails the verdict is control-failed and the Voynich is not scored.

## Rule

- Favored: Voynich A and B are above the null's q99 against both Bible and Pliny (all four cells).
- Refuted: all four cells are inside the null's 80% range.
- Else undecided.

## Descriptive, outside the rule

Relabeled Pliny against the Pliny reference (first 300,000 words held out as reference), and each
relabeled text against the other book's reference. They show whether the score can see Latin when the
reference is a different kind of book.
