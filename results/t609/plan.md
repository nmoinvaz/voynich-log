# T609 plan: partner leaves are alike because what he copied was topical, sheet by sheet

Issue #225. Written and committed before any T609 text was made or scored.

## Hypothesis (the scribe's process)

The scribe has on his desk a stack of loose bifolios, his tables and an exemplar. He takes the next sheet of the quire
from the stack, fills its first leaf and then its second, and reads the exemplar straight on. If the exemplar is
topical (recipes, plants and remedies), the two leaves of a sheet carry one subject, share Latin words, and so share
cipher words. Running Genesis does not do this enough.

## Can the evidence go both ways?

Yes. The positive control (d) shows whether shared plaintext can reach the Voynich value at all with these scribes.
If it cannot, nothing is concluded from (b) and (c).

## Fixed design

- **Scribes.** T595's pair, unchanged: T535's scribe writes section A, T581's writes section B (x .5, p_h .025).
  Their tables, revisions (per quire), cards, habit and reader are imported, not edited.
- **Writing order.** T554's shuffled stack: quires in binding order, sheets shuffled within each quire with
  `random.Random(seed)`; within a sheet the first-half leaf then the second, recto before verso. The text is put back
  in binding order before it is saved or scored. A and B are separate runs, as before.
- **Laid straight through.** The exemplar is read on continuously in writing order: the first sheet taken gets the
  first stretch of text on its two leaves, the next sheet the following stretch. This is the same as giving
  consecutive stretches to sheets and then shuffling them within the quire.
- **Seeds** 1030-1034, A and B. One book per seed is A plus B.

## Plaintexts

All are Latin, cleaned with Naibbe's `clean_line` (lower case, no diacritics, j to i, k to c, w to uu), cut to the
first 56,000 letters, and split into pieces of one or two letters with seed 461, as the Bible arm always was.

| Arm | Source and loader | Words available | Letters available |
|---|---|---:|---:|
| (a) latin | `vx.bible("Latin")`, Genesis on (`t461.units_of`) | first 60,000 | over 56,000 |
| (b) apicius | `dl/apicius` books 1-5, `t449_formula_copy.apicius` | 7,528 | 43,314 |
| (c) pliny | `dl/pliny` books 20-27 (plant remedies), `t449_formula_copy.pliny_books`, first 3 markup tokens dropped | 78,570 | over 56,000 |
| (d) chapter | `dl/bible/Latin.xml`, chapters of 3,000 letters or more | - | - |

- The words used per section are those the scribe reads before the pages are full. They are recorded per text.
- **Apicius is short.** The copy in `dl` has only books 1-5 (The Latin Library has no more). If a section needs more
  than 43,314 letters, the scribe starts the book again from the beginning. The repeated letters are reported.
- **(d).** Chapter k of the eligible list, in Bible order, belongs to sheet k (sheets sorted by quire and bifolio).
  Each of the sheet's two leaves starts at the chapter's first letter. A leaf that runs past the chapter's end starts
  it again. This is the most that plaintext sharing can give.
- **Dioscorides is left out.** `dl/dioscorides` is Greek. The Naibbe tables spell only Latin letters and the reader
  weighs readings with a Latin language model, so it cannot be enciphered and read without changing both.

## Measures

Partner excess and nesting slope by T554's `sheet_stats` (A and B pooled). The 12 T448 traits against Voynich A and
B, edge excess, types per 10k, singletons and reader accuracy, per seed and section.

## Controls, run first

1. (a)'s plaintext through T554's sheet arm unchanged (per-sheet tables), seeds 1030-1034: the median partner excess
   is inside T554's five-seed range, -1.72 to -0.59 (its median was -1.11).
2. (d) with the pair gives partner excess -7.72 or lower on at least 4 of 5 seeds.
3. Reader at least 98.5% on every text of every arm, with no shared spelling and no changed table edge.
4. T554's code on the Voynich gives -12.12.
5. Own check of the wrapper: with binding order and the Bible it reproduces T535 A seed 610 and T581 B seed 910
   byte for byte.

(a) with the pair, (d), controls 1, 4 and 5 are made and scored before (b) and (c) are written. Any failure:
control-failed, (b) and (c) get no verdict. If 3 fails on (b) or (c), no verdict is given either.

## Decision rule (issue #225)

- A seed **counts** when its partner excess is inside -16.59 to -7.72 and its nesting slope is below 6.47.
- **favored**: (b) or (c) has at least 3 of 5 counting seeds, while (a) is inside the interval on fewer than 3.
- **refuted**: neither (b) nor (c) has a median partner excess below -5.12.
- **undecided**: otherwise.
