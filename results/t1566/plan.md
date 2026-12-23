# T1566 plan: recount of T045 (issue #1169)

Written before any count. Sources read: the issue, results/t045.md, the T029
report (results/t483/recovered/f029.txt), the T045 and T029 task rows, F049 and
F029. Also the data files, and the closing-quote docstrings of
scripts/t045_separators.py and scripts/vx.py, printed with the header-only awk
command. The vx.py docstring states: ZL paragraph lines, Bible words = first
60k, fixed-size pseudo-pages.

## Counts
Per text (Voynich A, Voynich B, Timm, Latin, Italian, German, Finnish,
Vietnamese):

1. Edge MI: plug-in mutual information in bits between the last glyph of a word
   and the first glyph of the next.
2. Excess: edge MI minus the mean edge MI of 5 shuffles of the words within
   each page (unit lengths kept).
3. Hapax share: types seen once in a 10,000-token sample, divided by 10,000.

## Parse steps (blind pass)
- Voynich: dl/ivtff/ZL3b-n.txt. Loci of type P. Page and Currier language from
  the page header ($L). Delete <!...> comments; <-> and <~> separate words;
  delete other <...>. [a:b] takes the first reading. @n; codes are deleted.
  Braces are dropped and their letters kept. Split on "." "," and space. Words
  with anything but a-z are dropped. Pairs stay inside a line. Page = folio page.
- Also reported: the older loader, which deletes letters inside {...}.
- Timm: voynich_phase6/data/timm_generated_text.txt, lines not starting "#",
  split on space, one flat list, pages of 300 words. Pairs stay inside a page.
- Bibles: dl/bible/{Latin,Italian,German,Finnish,Vietnamese}.xml, seg elements
  in order, NFC, lower case, runs of letters, first 60,000 words, pages of 300.
  Vietnamese.xml (syllables) until the code is read.
- Glyph: one EVA or Latin character.
- Hapax: consecutive non-overlapping 10,000-token samples, mean over samples.

## Tolerances
- Edge MI (no draws) and hapax share: equal at the last printed digit
  (3 decimals in bits, 1 decimal in percent).
- Excess (draw-based): |T045 - recount| <= 4*sqrt(SE_t^2 + SE_own^2) + 0.0005,
  with SE_t = SE_own = sd/sqrt(5). sd is the standard deviation of edge MI over
  200 shuffles of my run. 5 is the draw count F049 states; if the code ran
  another count, that count replaces it.
- The range ends (.029, .147; 3.5%, 18.0%) take the tolerance of the text that
  sets them.
- No p values or floored shares are involved.

## Deciding rows
All three columns of the T045 table for the eight texts, the four range ends,
the F049 excess values, and the calls:
- edge MI excess separates: Timm lies outside the 5-language min..max and
  Voynich A and B lie on the language side of Timm;
- hapax share does not separate: Timm lies inside the 5-language min..max.

Draw-free rows are also judged under the older loader if only it reproduces
them; then the committed loader's values are reported beside them.

## Rule
supported: every deciding value matches and both calls follow. refuted: a
deciding value or a call fails, with the concrete case. undecided: a check
cannot run.

An unstated step is judged under the convention of the reviewed code, read only
after the blind pass is committed and pushed.
