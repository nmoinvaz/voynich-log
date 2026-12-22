# T854 plan

Committed before the gate, the placebo and the score. The rule is the filed one (issue #457, tasks.csv),
with Random(f'854:{label}'). No r has been computed on the marks as written: the sizing for the proposal
exchanged the marks within frame first.

## Inputs

| Text | File | sha256 |
|---|---|---|
| ZL | ZL3b-n.txt | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| IT2a | IT2a-n.txt | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |

## Rule

Every run of e in paragraph words. Its mark is 1 for a run of 2 or more. Its residual is the mark less the
book-wide mean for its frame: the word with each e run written as one unit, plus the run's index.

A near pair is two runs on one page, 2 to 8 words apart, whose frame words differ by 3 or more edits.
r = (mean residual product over near pairs, less its mean over 999 shuffles of word order within the page)
over the mean squared residual. p is one-sided.

| Verdict | Condition, ZL and IT2a |
|---|---|
| supported | in both: r >= .015, p <= .005, and the placebo r below half of r |
| refuted | p > .05 in both |
| undecided | otherwise |

Placebo: the earlier word is taken from the next page at the same word place, with the same lags and shuffle.

## Gate, per reading, before any real r

Every copy starts with the marks exchanged within frame over the book.

| Arm | Plant | Runs | Bar | A sound test fails it |
|---|---|---:|---|---|
| unplanted | none | 200 | supported at most 2 | at most 8% |
| habit | one level per page | 200 | supported at most 2 | at most 8% |
| plant | with chance .15 a run takes the mark of the nearest earlier eligible run | 20 | supported at least 18 | 0.7% ZL, 0% IT2a |

8% is the chance of 3 or more of 200 at p <= .005 alone; the floor on r lowers it. The plant arm's figure
comes from 100 planted copies of its own (`power.json`): 98 supported in ZL and 100 in IT2a, mean r .030.

## Fills the filed rule leaves open

1. All paragraph loci of every page count, with or without a Currier language (the filed counts).
2. Glyph units are T806's, and [a:b] takes a. A word with an unreadable glyph keeps its place and has no
   runs. Words are numbered in reading order down the page, across lines and drawing gaps.
3. The two runs of a pair sit in different words. In the edit count a whole e run is one unit.
4. A shuffle permutes the order of all words on a page. Line breaks and paragraph breaks stay where they are.
5. The mean squared residual is over every run.
6. Habit arm: each frame's marks go to its runs in the order of .7 x a normal page level + normal noise.
7. Plant arm: runs are taken in reading order. A run chosen to copy swaps marks with a later run of its
   frame, so each frame keeps its count. The source is the latest earlier near-pair partner.
8. The gate draws its 999 shuffles once per reading and tests every copy on them. The score draws its own.
9. A gate copy is supported when its reading meets r, p and the placebo condition.
10. The next page is the next page with paragraph text in file order. The current run's word place less the
    other run's is 2 to 8, each shuffled within its own page.
11. A paragraph runs from one <%> line to the next. In a shuffle a word takes the paragraph of its new place.
12. A and B apart: pairs on pages of that language, book-wide frame means, their own mean squared residual.
    i runs: the same test with i for e.
13. Frames are numbered in sorted order; pages and readings are taken in a fixed order.

## Order

1. Commit this plan, the script, the fixture and the power runs.
2. Run the gate with and without python -I, check the two are byte-identical, and commit it.
3. Run the placebo and commit it.
4. Score only if the gate passes.
