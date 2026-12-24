# T1762 plan (issue #1368)

Do Currier A and B differ more than two scribes of the Nuremberg council writing the same kind of
letters, on T181's glyph-pair measure? A new test. Measure only.

## Seen before this plan

A structure survey of the corpus: XML tags and their nesting, page names, lines per writer ID, the
character inventory, and a few lines of markup to settle tokens. No pair distribution and no JS of
any group has been computed.

## Data

* Nuremberg Letterbooks, books 2 to 5, `dl/t1762_nuremberg` (Mayr et al., CC-BY 4.0, Zenodo
  10.5281/zenodo.13881575). `shasum -a 256 -c SHA256SUMS` passed on all files.
* `dl/ivtff/ZL3b-n.txt` for A and B, `dl/bible/Latin.xml` and `Italian.xml` for the control.
* Loader, pair counts and JS come from `scripts/t1383_recount.py`, imported unchanged:
  `load_lines`, `pairs`, `js`, `bible`, settings `CODE` (paragraph loci, `ch sh cth ckh cph cfh` as
  one glyph, pairs with `^` and `$`).

## Nuremberg text

Steps the issue leaves open are chosen here.

* Text from `diplomatic-regularised`. `<ex>` removed. Each outermost `<expan>` is its surface
  letters plus one mark, `*`, as in the dataset's basic files.
* `<del>` and `<note>` dropped. `<add>`, `<hi>`, `<ab>` kept. A word holding a `<gap>` is dropped.
* NFC, lowercase, NFC. Letters, combining marks and `*` are kept; every other character splits
  words. Each code point is one glyph, as T181 treats Latin and Italian.
* Words broken at a line end stay two words.
* Only lines whose `writerID` has no comma. Writer IDs are taken to name one person across books.
* A line repeated in two letter files (same page, line ID and words) counts once.
* A page is one `imageFilename`; pages follow the sorted basic file names, book 2 to book 5.
* A writer's page holds only that writer's words on that page.

## Size, draws and R

* Size N is the glyph-pair count of the smaller of ZL3b's A and B. A writer qualifies with at least
  N glyph pairs. The issue says "token counts"; pairs are used because they are the unit the writers
  qualify on.
* A draw takes a group's pages in random order, without replacement, until they hold at least N
  pairs. Pages stay whole. The drawn pages, sorted in page order, are split alternately into two
  halves (odd and even). The smaller of A and B is therefore used whole, the same in every draw.
* 200 draws. Group `g` in draw `d` uses `random.Random("1762:g:d")`, so each group has one sample per
  draw, shared by all its comparisons.
* R(g, h) = JS(g, h) / mean(JS(g's halves), JS(h's halves)).
* R_AB uses ZL3b's A and B pages. Writer-pair R uses every pair of qualifying writers.

## Controls

Both are scored before the manuscript. A failed control means control-failed, and R_AB is not
computed.

* Positive (the issue's): T181's Latin and Italian Bibles. All words of each, cut into consecutive
  pages of Q pairs, Q being the median pair count of the qualifying writers' pages; the short last
  page is dropped. Same draws. Pass: R_LatinItalian above the largest writer-pair R of the same draw
  in at least 195 of 200 draws.
* Negative (added for this task, not in the issue): the pages of the writer with the most pairs,
  split alternately into two groups of one scribe. Pass: that R below the largest writer-pair R of
  the same draw in at least 195 of 200 draws.

## Forecast gate

From counts alone: at least 4 qualifying writers (6 pairs). Else control-failed and no writer JS.

## Decision

With M(d) the largest writer-pair R in draw d:

* supported: R_AB(d) > M(d) in at least 195 of 200 draws;
* refuted: R_AB(d) < M(d) in at least 100 of 200 draws;
* mixed: otherwise.

Abstain (undecided): a checksum fails, the loader meets a case this plan does not cover and that
changes a count, or runs differ.

## Not deciding

* Herbal A against herbal B (`$I=H`), at the smaller herbal size, beside writer pairs and the two
  controls' writer maximum at that size.
* Letter forms merged (`ſ` to `s`, `ʒ` to `z`, `ı` to `i`) for the writer pairs, beside R_AB.
* The JS values beside T181's.

## Order of commits

1. This plan and the script.
2. Writer counts, forecast and the Latin-Italian R draws. No writer JS.
3. Writer-pair R, both control gates.
4. R_AB and the non-deciding values, only if both gates pass.

## Commands

From the worktree root, one process, `DL` being `~/Source/voynich-log/dl`. Each stage exits nonzero
when its gate fails.

```
nice -n 10 python3.14 -B -s -P scripts/t1762_run.py STAGE DL results/t1762
```

`STAGE` is `control`, `writers` or `voynich`. The check run repeats all three with
`PYTHONHASHSEED=0` to `4` into scratch folders and compares bytes.
