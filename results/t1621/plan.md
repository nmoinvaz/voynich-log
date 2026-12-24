# T1621 plan: title words against later paragraph openers

Fixed before any value it judges. Measurement only; no word is read or identified.

## Seen before this plan

- ZL3b herbal title words scored with each language's own tables: 17.2% odd against 4.9% of
  all other words (T1618, T1608). The odd title words listed in `results/t153.md`.
- T373's table of first words. F151 (paragraph first lines are written in a display style).

No IT2a oddness value and no odd share of later paragraph openers has been computed.

## Oddness

`scripts/anomaly_map.py` `build()` run unchanged through `scripts/t1621_lib.py`:

- its line loader reads the transcription being scored (same code, other file name);
- each language's `odd()` is rebound to its own tables, as T1618 did;
- page headers ($I, $L) come from ZL3b, as `build()` reads them. IT2a's headers agree on both
  fields for every page it has.

So a word's score is bits per glyph under its language's glyph-pair model over all paragraph
words of that transcription, minus the language mean, rounded to 2 decimals.

## Words and pages

Built as T153 builds them, on the transcription being scored.

- Clean word: none of T153's six flags. Four come from the scored file (alternative reading,
  ligature, rare glyph code, uncertain space). Two compare with the other file: it reads the
  word differently, or splits the line differently. For IT2a the other file is ZL3b. A line
  whose words do not match the map is skipped and counted.
- Herbal page: $I=H.
- Paragraph: starts at a line marked `<%>` or with locus type `@`, or at a new page
  (`anomaly_map` and T373's layout use the same rule).
- Title word: the first word of the page's first line, if clean. A page whose first word is
  not clean has no title word. This is T153's convention.
- Later opener: the first word of the first line of each later paragraph, if clean.
- Eligible page: at least two paragraphs, a clean title word and at least one clean later opener.

The issue's "first clean word" could also mean the first clean word found anywhere in the first
paragraph line or page. T153's code takes position one only, so that decides.

## Odd flag

Top 5% within the word's language: among the clean words of herbal pages of that language,
cut = sorted scores at index int(.95 n); odd if score >= cut. These are the cuts of T153's
"Herbal A" and "Herbal B" rows. A single cut over A and B together (T153's "Herbal" row) is
reported as exploratory.

## Statistic and null

- Statistic: odd share of title words minus odd share of later openers, pooled over eligible
  pages (openers pooled as words).
- Null: 10,000 draws, `random.Random(1621)`. On each page the title label goes to a word drawn
  uniformly from the title word and its later openers, the title itself included, as T373 drew.
  p = (1 + draws with statistic >= observed) / 10,001, one-sided.
- The issue says "swaps of the title label with a random later opener". Read literally the title
  never keeps its label, which is not a permutation test and favors support. The literal
  reading is reported as exploratory beside the deciding one.

## Positive control, scored first

- Dioscorides without the editor's footnotes: `strip_notes` from `scripts/t1402_wrap.py`, then
  `dioscorides()` from `scripts/t153_odd.py` (834 chapters and 93,677 words expected).
- Odd as T153's Dioscorides row: `odd_scores` over all words of that text, one cut at the 95th
  percentile of all its words.
- Poured as T373 did: `voynich_pages()` and `pour()` from `scripts/t373_herbal_names.py`,
  chapters of at least 40 words, one per herbal page in T373's order (A pages, then B),
  cut at the page's word count. The layout is ZL3b's.
- Title = chapter-first word; openers = first word of each later paragraph. Pages with at
  least two paragraphs after pouring.
- Passes if the statistic is positive and p < .01. If it fails, the verdict is control-failed
  and the manuscript is not scored.

## Decision (IT2a)

In this order:

1. control-failed, if the control fails;
2. undecided, if fewer than 30 eligible pages;
3. refuted, if the statistic is 0 or below, or p > .05;
4. supported, if p < .01;
5. mixed, otherwise.

ZL3b gets the same numbers and does not decide.

## Reported beside, not deciding

A and B pages separately. Share of title words and of later openers beginning with a gallows
(first letter k, t, p or f), over the eligible pages. Clean marks of the scored file only
(without the two cross-file flags), since with them the two transcriptions keep nearly the
same words and IT2a is not an independent replication of ZL3b.

## Checks

- Two runs compared with `cmp`; `PYTHONHASHSEED` 0 to 4 compared the same way.
- `build()` on ZL3b through the wrapper must give T1618's corrected herbal row
  (17.2% against 4.9%, p .00056). If not, stop and find why before scoring IT2a.
