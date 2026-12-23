# T1705 plan: do run lengths lean apart between the paragraphs of a page?

Issue #1309. A new test, not a recount. T1678 found that the paragraphs of a page lean differently in
their ch/sh, o/qo and t/k twins. T1679 found that pages lean in their e and i run lengths. This asks
whether the run lengths also differ between the paragraphs of one page, beyond the page's own lean. If
a scribe's stroke count changes at a pause between paragraphs, they should. A count set once per page
does not. No decoding: word forms and their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1678's plan, script and report, including its paragraph values for the glyph pairs.
* T1679's plan, script and report, including its page values for run lengths (`IT2a` mean z² 4.56), and
  the counts in its `IT2a` cell file (109 pages, 5,987 tokens in strata, 5,400 in cells).
* T1639's twin lists with their pooled mid-line token counts.
* No paragraph cell, share, `O` or `z` for run lengths has been computed for any file.
* `scripts/t1705.py` has run only its self-test, on made-up data and the twin lists.

## Data and code

| File | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/IT2a-n.txt` | decides | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` | exploratory | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `results/t1705/t1639_pairs.md` | twin lists | `c22b414953c67770a0806f0d3918ec9fdd47e8c6539683c5f8999442ee2a315e` |
| `scripts/t1671.py` | paragraphs, strata, gates, score | `41826da362bdc7943335944f062c281fbc012782da8200cae84f7ac4720db0c9` |
| `scripts/t1663.py` | cells, z, null, plant | `ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137` |
| `scripts/t1678.py` | unplanted arm | `5b1e0938d7746074c3b2d0e34f1cdae48e82d83c7eb88811ed916d5aa5032d15` |

The script checks these and the loader files before it runs. `t1639_pairs.md` is a copy of
`results/t1679/t1639_pairs.md` from origin/main, because this branch is based on `runs/i1281-t1678`
(coordinator's instruction), which does not hold T1679. `scripts/t1705.py` imports the three scripts
and changes none. No solver is run.

## Units

* Loader: T1607's, as T1678 used it: `P*` loci with locator `@` or `+`, words with `?` or `!` dropped,
  lines with 4 or more words. `GC2a` is rendered to EVA with the T442b table.
* Paragraph: from `<%>` to `<$>`, over every `P*` locus of a page. A mark out of order stops the script.
* The script stops unless each page's paragraphs joined equal T1663's lines, and unless its tokens
  equal T1663's.
* Token: a mid-line word (not first or last of its line) that is a side of a twin.
* Twins: T1679's. Each file uses its own T1639 list. The longer form is A. `aiiin`/`aiin` is left out.
  That leaves 12 `e` and 8 `i` twins per file, and no word is in two. The script stops unless the
  pooled mid-line count of every listed word equals T1639's.
* Stratum: Currier language x run class (`e` or `i`) x twin x fifth of the line x page.
* Cell: a paragraph and a run class. Choice: the issue says "paragraph x twin cells" and "as T1678",
  whose cells are a paragraph and a glyph pair, with each twin in its own stratum. So the run class
  takes the pair's place. A cell per single word twin would hold very few tokens and is not run.
* `O` is the cell's count of longer forms. `E` and `V` are summed over the strata of its tokens:
  `E = sum n K / N`, `V = sum n (N-n) K (N-K) / (N² (N-1))`. `z = (O - E) / sqrt(V)`.
* A cell enters with `V` at least .5, as T1678, compared as exact fractions. Choice: T1679 used 1 for
  its page cells. A page with one paragraph holding the class gives `V` of 0, so only pages with 2 or
  more such paragraphs enter.

## Statistic and null

* The mean of `z²` over the cells, `e` and `i` together.
* 10,000 permutations of the longer and shorter labels within each stratum, so within a page.
  `random.Random(1705)`, one generator per file. p = (1 + permutations at or above the observed) /
  10,001, with a 1e-9 slack. One-sided. The 99th percentile is the 9,900th smallest.
* `cells_<file>.json` holds each cell's token count and `V`, and counts of pages and paragraphs. It
  holds no `E`, `K` or `O`.

## Planted copies

The copy keeps every stratum's `N` and `K`, so each page keeps its own lean. Each paragraph draws one
sign by a fair coin, used for both its classes (choice, as T1678). Within a stratum the labels are
redealt with each token's odds of the longer form multiplied by `exp(.6 x sign)`, redrawn until the
total is `K`.

## Gates and arms, in order

1. **Forecast**, from counts alone: 1,000 planted copies (choice, as T1678), `random.Random(17051)`
   (choice). At least 970 must exceed the null 99th percentile. Else **control-failed**, and nothing
   more is scored for that file. Cells and forecast are committed before any paragraph is scored.
2. On a failed forecast only, the plant that would pass is sought (`power` phase): shifts .65, .70, ...
   up to 3.0 (choice), 1,000 copies each from `random.Random(17051)`, the first with 970 or more.
3. **Positive control**: 20 planted copies, `random.Random(17052)` (choice). At least 18 must exceed
   the null 99th percentile. Else **control-failed**, and the manuscript is not scored.
4. **Unplanted null arm**, not deciding: 20 copies redealt with no plant, `random.Random(17053)`
   (choice). The count above the null 99th percentile is reported beside the control.

`GC2a` runs the same gates. A `GC2a` gate failure drops only `GC2a`. An `IT2a` failure stops both.

## Decision, from `IT2a` only

1. **control-failed**: an `IT2a` gate missed.
2. **undecided** (choice): no `IT2a` cell has `V` of .5 or more.
3. **supported** (run lengths change from paragraph to paragraph): p < .01.
4. **refuted**: p > .05.
5. **mixed**: otherwise.

A bug, a hash mismatch or a difference between two runs stops the task. No bar changes after a value
is seen.

## Reported, not deciding

* The statistic and p for `e` and `i` apart, for each Currier language, and for the first paragraph of
  a page against the later ones, from the same permutations. "First" is the first paragraph on the
  page in file order.
* `GC2a`, the whole score.
* A graph of the observed value against the null. The histogram comes from the deciding permutations.

## What the statistic cannot tell apart

* A change at a paragraph break from a drift down the page, or a lean that lasts a few lines.
* A state of the pen from vocabulary acting through neighbor words, which the null does not hold.
* A paragraph state from the habits of a paragraph's first line, which is not held apart.
* A scribe's habit from a transcriber's. Runs of `e` and `i` strokes are counted by eye.
* `V` near .5 gives `z²` few possible values. The permutation null holds the same margins, so p stays
  valid, but one cell says little.
* The forecast and the positive control share one plant model.
* A refuted result rules out leans of the planted size, not smaller ones.

## Commands

Python 3.14, standard library, `nice -n 10`, one process.

```
python3.14 -B -s scripts/t1705.py check
bash scripts/t1705_phase.sh cells    <dl>
bash scripts/t1705_phase.sh forecast <dl>
bash scripts/t1705_phase.sh control  <dl>
bash scripts/t1705_phase.sh score    <dl>
bash scripts/t1705_repeat.sh <dl> <scratch>
```

Each of cells, forecast, control and score is committed before the next runs. The first run uses
`PYTHONHASHSEED=0`. The repeat makes every output again under seeds 0 to 4 and compares with `cmp`.
