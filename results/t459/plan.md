# T459: does scribal hand drive vocabulary?

Written before any scoring. Only page headers and page counts were read first.

## Hypothesis

Each scribe, copying at his own desk, carries his own habits of spelling and word choice.
Pages of one section then differ more between hands than within a hand, beyond what quire
drift gives.

## Data

ZL3b paragraph text (`t130_133.zl_lines`), one bag per page. `$H` is Lisa Fagin Davis's hand
attribution (IVTFF format: reserved for her hands since version 1.7; `$C` is Currier's).

## Known from headers, before scoring

- Herbal (H): hands 1, 2, 3, 5 have enough pages.
- Cosmological (C): hands 2 and 4; four quire blocks, so four relabelings. Untestable.
- Stars, text, biological, astronomical, pharmaceutical: one eligible hand. Untestable.
- So at most one section can be tested, and by the fixed rule the verdict is **untestable**.
  Herbal is still scored, as description only.
- Herbal quires mostly mix hands. Under one label per whole quire, herbal has no contrast.
- Hand and language are confounded in herbal (hand 1 is A; 2, 3, 5 are B).

## Test

- **Eligible:** hands with at least 3 pages in the section; others are dropped.
- **Block:** the pages of one quire written in one hand (equal to the whole quire where the
  quire has one hand). This departs from "whole quires" because mixed quires have no single label.
- **Primary statistic:** page distributions of glyph bigrams inside words, word edges included.
  For each pair of hands, mean Jensen-Shannon divergence between their pages minus the average
  of the two within-hand means; averaged over hand pairs. Page-length bias cancels.
- **Secondary (report only):** the same on word types.
- **Null:** permute block hand labels, 10,000 draws; p = (1 + null >= observed) / 10,001.
- **Testable:** at least 100 distinct block relabelings.
- **Language fixed:** herbal B pages only (hands 2, 3, 5).

## Rule (from the issue)

Supported if p < .01 in at least 2 testable sections; refuted if p > .2 in all testable sections;
otherwise undecided; untestable with fewer than 2 testable sections.

## Controls, run first

- **Positive:** herbal hand-1 pages only. Draw 20 splits of its quires into pseudo-hands (4 quires
  against the rest); in the pseudo-hand, turn a fraction f of `o` into `a`. p is exact over all
  such splits. f = 1, 2, 5, 10, 20, 40%. **Passes** if f = 5% reaches p < .01 in at least 16 of 20.
- **Negative:** 20 random block relabelings of the herbal pages. At most 2 may reach p < .05.

If a control fails, herbal is not scored.
