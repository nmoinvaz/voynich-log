# T1765 plan (issue #1371)

Is the A and B difference carried by a few glyph pairs, as two scribes' habits are, or spread over
many, as between two languages? A new test. Measure only.

## Seen before this plan

* All of T1762's outputs (this runner wrote them): JS of every group pair, R, pair-type counts of A,
  B and the six writers, and the share of each letter form per writer.
* For this task, counts of single letter forms over all writers: i, ı, j, ȷ, s, ſ, z, ʒ.
* No pair term and no C of any comparison has been computed.

## Data and reuse

* The corpus, loader, groups, page cuts and draws are T1762's, imported from `scripts/t1762_run.py`
  and `scripts/t1383_recount.py` unchanged. See [T1762's plan](../t1762/plan.md) for the Nuremberg
  text rules.
* `dl/t1762_nuremberg`: `shasum -a 256 -c SHA256SUMS` passed on all 4,887 files.
* ZL3b from `dl/ivtff/ZL3b-n.txt`; Latin and Italian from `dl/bible`.
* Unit: a glyph pair inside a word, word start `^` and end `$` included, `ch sh cth ckh cph cfh` one
  glyph in EVA. Paragraph loci only.

## Changes from T1762

* Seed: group `g` in draw `d` uses `random.Random("1765:g:d")`.
* Letter forms merged is the deciding text: `ſ` to `s`, `ʒ` to `z`, `ı` to `i`, `ȷ` to `j`. T1762
  did not merge `ȷ`; the issue names dotless j. None of the four may appear in either Bible, and the
  script stops if one does.
* The statistic.

## Statistic

For two samples with pair shares p and q and m = (p+q)/2, pair x has the term
(p log2(p/m) + q log2(q/m)) / 2. The terms sum to the JS. C is the sum of the 10 largest terms over
that sum. A sample is the group's drawn pages, both halves together.

N is the glyph-pair count of the smaller of A and B. A draw takes whole pages in random order until
they hold at least N pairs. 200 draws. A writer qualifies with at least N pairs. Latin and Italian
are cut into pages of Q pairs, Q the median pair count of the qualifying writers' pages.

## Forecast gate

From counts alone: at least 6 qualifying writers (15 pairs). Else control-failed and no C.

## Controls

* Positive (the issue's, a gate): in at least 195 of 200 draws, every writer pair's C is above C of
  Latin-Italian in the same draw. The issue's "every writer pair's C must exceed" is read per draw,
  all 15 pairs at once, as the decision rule reads the smallest writer pair. The count for each pair
  alone is reported and decides nothing. If the gate fails: control-failed, and A and B are not
  compared.
* Negative (added, not a gate, since the issue names none): the pages of the writer with the most
  pairs, split alternately into two groups of one scribe. Expected: its C below every writer pair's
  C in at least 195 of 200 draws. A miss is reported as a limit and does not change the verdict.

## Decision

With m(d) the smallest writer-pair C in draw d:

* supported: C_AB(d) >= m(d) in at least 195 of 200 draws;
* refuted: C_AB(d) < m(d) in at least 195 of 200 draws;
* mixed: otherwise.

Abstain (undecided): a checksum fails, the loader meets a case no plan covers and that changes a
count, the terms do not sum to the JS, or runs differ.

## Not deciding

* C with raw letter forms, for the writer pairs and the positive control.
* k of 5 and 20.
* The 10 pairs of A and B with the largest mean term over the 200 draws, with the draws in which
  each is in the top 10.
* Herbal A against herbal B (`$I=H`) at the smaller herbal size, beside the writer pairs and
  Latin-Italian at that size.
* The number of pair types in each comparison.

## A known weakness of the rule

A top-10 share tends to be larger when a comparison has fewer pair types. A and B held 372 and 339
types in T1762; the writers held 642 to 718. That alone would raise C_AB against the writer pairs,
toward supported. The rule is kept as written.

## Order of commits

1. This plan and the script.
2. Writer counts and the forecast. No C.
3. Writer-pair, Latin-Italian and split-scribe C, and the control results.
4. C_AB and the values that use A and B, only if the positive control passes.

## Commands

From the worktree root, one process, `DL` being `~/Source/voynich-log/dl`. A stage exits nonzero
when its gate fails.

```
nice -n 10 python3.14 -B -s -P scripts/t1765_run.py STAGE DL results/t1765
```

`STAGE` is `counts`, `control` or `voynich`. The check run repeats all three with
`PYTHONHASHSEED=0` to `4` into scratch folders and compares bytes.
