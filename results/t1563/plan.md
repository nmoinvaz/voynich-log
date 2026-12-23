# T1563 plan: recount of T291

Written before any count.

## Inputs
results/t291.md, t287.md, t253.md, the T291, T287, T253 rows, F292, and the shared code
(S79 fabriquer2, REGLAGES, INTERVALLES2, scripts/mx.py and the vx loader it imports).
t275_scalefree.py and t280_s79_pages.py are not imported in the blind pass, because they import
a T253 script.

## Parse steps
1. Voynich: vx.lines() (ZL paragraph lines). Page id = folio with a trailing panel digit removed.
   Language, quire ($Q) and page letter ($P) from the page header of the first panel.
   Keep pages with 30 or more words, languages A and B separately.
2. Features (blind reading, each a value of one word): glyph g present (g in 5% or more of the
   language's words); first glyph g, last glyph g (3% or more); the 10 commonest 2-glyph starts
   and 10 commonest 2-glyph endings; the 10 commonest words; length in glyphs.
3. Oddness of a page = mean over features of (page mean - language mean)^2 / (variance / page words),
   mean and variance over all words of the kept pages of that language.
4. Groups = quire x language with 4 or more kept pages, ordered by $P.
   Difference = mean oddness of pages 3.. minus mean of pages 1-2. Value = mean over groups.
   Slope = OLS slope of oddness on rank 0.. per group, mean over groups.
   "Later > first" = groups with a difference above 0.
   Bootstrap: 2,000 resamples of groups, random.Random(1), ends = sorted[50] and sorted[1949].
   A+B pools the groups of both languages.
5. Controls: fabriquer2 B layout and pool from section("B", reserve), settings from the T287 report,
   reserve 147, seeds 21, 22, 23. Each layout page takes its folio's quire and $P; panels merged.
   Near-the-pen (blind reading): the view is the previous page plus the current page. In the
   page-copy branch the source is, with probability v = 0.8, one of the last L = 60 words in view,
   else any word of the current page (any word in view if the current page is empty).
   CONTINUOUS keeps the previous page across quire starts; RESET empties it at each quire change
   in layout order. Steps 2-4 per seed; the 3 seeds' groups are pooled.

## Tolerances
- Counts (groups, quire starts, later > first on Voynich) and Voynich differences and slopes:
  equal at the last printed digit.
- Voynich interval ends: 4 * sqrt(2) * SE_boot + half the last printed digit. SE_boot is half the
  distance between the quantiles at p +/- sqrt(p(1-p)/2000) of the own bootstrap, p = .025 or .975.
- Generated values: 4 * sqrt(SE_target^2 + SE_own^2) + half the last printed digit, SE from the
  spread of the 3 per-seed values (sd/sqrt(3) for means, sd*sqrt(3) for summed counts),
  SE_target = SE_own.
- Generated interval ends: as above with SE_own^2 = SE_seed^2 + SE_boot^2.

## Deciding rows and rule
Every number of the T291 table and of F292, the quire-start count, the two gates
(RESET lower end above 0; CONTINUOUS includes 0) and the call (control-failed).
supported: every deciding value matches and the gates and call follow.
refuted: one fails, with a concrete case. undecided: a check cannot run.
Values whose step is unstated are judged under the reviewed code's convention, read after the
blind counts are pushed.
