# T1493 plan: recount of T274 (F276)

Written before any count. Sources: results/t274.md, results/t253.md, results/t253_control.md, the T274
and T253 rows of tasks.csv, F276, and the header of the ZL3b file.

## What is counted (Voynich B)

- The number of B pages with 30 words or more.
- The median overdispersion of T253's features with words permuted across all B pages, and within
  quire, hand, section, quire x section, and runs of 4 consecutive pages.
- The T250 and T273 model rows are taken as printed and not checked.

## Parse steps (first pass, my choices where the reports say nothing)

1. Text: dl/ivtff/ZL3b-n.txt.
2. Page headers give language ($L), hand ($H), quire ($Q) and section ($I).
3. Loci: paragraph text (type P) only.
4. Markup: comments, `<%>` and `<$>` removed; `<->` and `<~>` split words; `[a:b]` takes `a`; braces
   removed with their letters kept; `'` removed.
5. Words split at `.` and `,`. A word holding `?`, `@` or anything but lowercase letters is dropped.
6. Pages: $L=B with 30 words or more. Folio order is file order.
7. Glyphs: cth, ckh, cph, cfh, ch and sh are one glyph each; every other letter is one glyph.

## Features (first pass)

Picked by count over the B pages, ties by first appearance:

| Family | Kept | Share of |
|---|---:|---|
| glyph | 15 | the page's glyphs |
| first glyph | 8 | the page's words |
| last glyph | 8 | the page's words |
| first 2 glyphs | 10 | the page's words |
| last 2 glyphs | 10 | the page's words |
| word | 20 | the page's words |
| mean word length in glyphs | 1 | the page's words |

A one-glyph word has no 2-glyph start or ending.

## Statistic

- V = sum of w (x - xbar)^2 / sum of w over pages. x is the page's share, w its denominator, xbar the
  pooled share.
- A draw shuffles words among the pages of each group and keeps each page's word count.
- Overdispersion of a feature = observed V / mean V over the draws. The table value is the median over
  features.
- Groups: all B pages; quire; hand; section; quire x section; consecutive blocks of 4 in the list of B
  pages (the last block takes what is left).
- 2,000 draws per grouping, fixed seeds. SE_own comes from 1,000 bootstrap resamples of the draws.

## Tolerances

- Page count, groupings and feature definitions: exact match.
- Each of the six medians: |recount - T274| <= 4 sqrt(SE_target^2 + SE_own^2) + 0.005.
  SE_target = SE_own sqrt(2000 / N_target), with N_target the draw count T274's code ran.
- Values from T253's B row (median 5.8, glyph e 14.3): same rule with half digit 0.05.
- No tolerance involves a p or a share at 0 or 1.
- If a value depends on set or dict order, it is reported over hash seeds 0 to 4 and judged by the
  spread.

## Second pass

After the first-pass counts are committed and pushed, I read T274's code. Each step this plan left open
and the code does differently goes to unstated.csv with its effect, and the recount is rerun under the
code's convention. If the logged values need the loader as it ran when T274 was logged, that loader
judges and the committed loader's values are reported beside it.

## Decision rule

- Deciding rows: the B page count, the six Voynich B medians, and the reading (grouping explains about
  a third; pages still differ from their neighbors 3.64 times chance).
- **supported**: every Voynich value matches and the reading follows.
- **refuted**: one fails under the reviewed code's convention, with a concrete case.
- **undecided**: a check cannot run.
