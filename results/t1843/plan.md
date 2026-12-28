# T1843: a scribe who picks spellings by matching the page

Issue #1451. Follows T1840 (F1920). Fixed before any text of this task was scored.

## The scribe

T1840's combined scribe (4 tables, run-together rate .08, joining strength .10 on a .90 chart, T1837's first-word line
cycle), unchanged, plus one habit. Before each word that is not run on to the one before, the scribe is shown the page:

* at a line opening other than a paragraph's first, the opening word of the line above;
* elsewhere in a line, the word just written and the word above it (T348's cover);
* at a paragraph's first word, nothing.

On a share g of those words (coin from `glance <seed>`), he re-picks among the unit's decodable spellings from the
tables on the desk (the charted table kept when the chart named one) the one that best matches the page:

* at a line opening, the glyph-bigram Dice similarity of the glyphs after the first to those of the word above, less 1
  when the first glyph is the same as that word's: the same body under a different opening;
* elsewhere, the higher Dice similarity to the word just written or to the word above.

Ties fall to card weight. Glyph-bigram Dice counts the bigrams of the word with its edges marked.

## Controls (`control`), before any fit

1. With g = 0 the scribe reproduces T1840's committed combined text for B seed 720: every stored field equal.
2. At g = 1, B seed 700: a shuffled key reads under 50%.
3. Lines shuffled inside paragraphs: mean absolute opening MI z at most 2.
4. Words shuffled inside lines: edge MI excess within .01 of zero.
5. At g = 1 the habit changes some spellings and the text still reads back at 99% or more.

If any control fails, nothing is fitted or scored.

## Fit (`fit`)

g in .25, .5, .75 and 1 on seeds 730 to 732, Currier B only, with T1840's 26 traits and bands against the manuscript
values committed in `results/t1840/controls.json`. A trait is in band at 2 of 3 seeds. Choose the g with the most
traits in band, then the most of the eight, then the smaller g, among those whose texts all read back at 99%.

The eight are the traits both T535 and the combined scribe miss in F1920: echo peak, same-opening O/E, opening MI z in
paragraphs, same word twice O/E, opening q>ch O/E, opening d>q O/E, split share at full section size, and the
whole-word share of the link.

## Held out (`run`)

The chosen g and the combined scribe (g = 0) on seeds 735 to 739, in B and in A. A trait is in band at 3 of 5 seeds.

* **Supported:** in both sections the page scribe has more of the 26 traits in band and more of the eight than the
  combined scribe.
* **Refuted:** in neither section does it have more of the 26 or more of the eight.
* **Mixed:** otherwise.
* **Undecided:** any text that cannot be written, or any page-scribe text reading back under 99%.

Section A takes no part in the fit. The eight traits are the target of the habit's design, so the result speaks to
the model, not to the manuscript. Nothing here reads or decodes the manuscript.

## Repeat (`sets`)

B seed 735 for both scribes under PYTHONHASHSEED 0 and 1: identical, and equal to the held-out runs.

## Commands

`sh scripts/t1843_run.sh WORK results/t1843 STAGE` for STAGE `control`, `fit`, `run` and `sets`, with WORK a folder
outside the repository.
