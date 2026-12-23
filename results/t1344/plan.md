# T1344 plan: recount of T689 (items 1 and 3 by hand)

Written before any count.

## Sources read before the counts

- results/t689/t689.md and plan.md, T689's and T1344's tasks.csv rows, finding F798.
- The method T689's plan names ("T389's, unchanged"), which the two T689 files do not spell out: the
  task rows, reports and code of T219, T225, T325, T335, T389 and T414 (t219_core.py, t225_grid.py,
  t325_oddity_screen.py, t327_oddity_screen2.py pairings, t335_left_to_right.py sep, t389_panel.py
  item1 and item3, t414_load.py, t130_133.zl_lines, mx.py, scorecard.structure), and t668_hands.py
  for the hand loader. None is a T689 or T678 file. Nothing is imported from them.
- Not opened: any T689 or T678 script, and any .json, .log or .txt under results/t689/.

## Parse

- dl/ivtff/ZL3b-n.txt and IT2a-n.txt. Page header `<fNr> <! $..>`: $H (hand), $L (language), $Q (quire).
  A value that is not a word character (f115r, $H=@) means no hand.
- Text lines: locus type P only. `[a:b]` becomes a; `<->` becomes a word break; other `<..>` removed;
  `{..}` braces removed; `,` is a word break. A word is kept only if it is all a-z.
- Glyphs: cth, ckh, cph, cfh, ch, sh, else single letters.
- Paragraph starts at `<%>`, at locus `@`, or at a new page. A line is one locus with a kept word.
- Cell: one hand in one language. Pooled: all pages of a language, with or without a hand.

## Item 1

- Adjacent in-line pairs. MI excess = MI minus the mean MI over shuffles of the second members
  (seeds 0, 1, ...).
- T219: Random(2), 10 samples of min(4000, all) pairs, 5 shuffles; ratio = summed excess of the cut
  pairs over summed excess of whole pairs; gain = both-off ratio minus first-off ratio; empty word "-".
- T225: pairs without equal or one-edit words; 3 x 3 strips (a, b); 3 shuffles; best cell = first maximum.
- Positive: gain >= .30 and best cell has a >= 1 and b >= 1.

## Item 3

- Pairs word i, word i+1; second word of 2 glyphs or more. CMI of previous last glyph with the first
  glyph given the rest, and with the rest given the first glyph.
- Null: 100 permutations of second words within (paragraph, place in line, held part), Random(3), one
  generator for both statistics, first-given-rest first. z uses the population SD.
- Positive: first z >= 3 and above the reverse z.

## Readings of steps T689's plan leaves open (blind pass)

- Size-matched draw: Random(689) started afresh per reading and cell; the pool is the language's pages
  that have a hand, in file order; each draw shuffles the pool and adds pages until the word count
  reaches the cell's; the drawn pages are scored in file order. Positive = the item's full rule.
- Leave one quire out: drop the cell's pages of one $Q; report all values.
- A cell is scored at 4,000 adjacent in-line pairs or more.

## Tolerances

- Page, word, line and pair counts, cell names, yes/no calls, best-cell names: exact.
- Draw-based values (gain, T225 bits, z): |T689 - own| <= 4 * sqrt(2) * SD + half the last printed
  digit. SD = standard deviation of the own value over 20 other seeds of the same draw count (T219:
  sample seeds 101-120 with shuffle seeds moved too; T225: other shuffle seeds; z: seeds 101-120).
  SE_target is taken equal to SE_own, the draw counts being the same.
- Leave-one-quire-out values use the SD of their parent cell. Pooled values use their own exact
  comparison at half the last printed digit (no reseeding).
- Draw-positive counts k of 20: 4 * sqrt(2) * sqrt(20 p (1 - p)) + 0.5 with p = (k_own + 1) / 22.
- Ranges ("17 to 20 of 20", quire ranges): each end checked like a single value with the largest
  tolerance among its cells.

## Deciding rows

Everything F798 states, in both readings where it gives them: item 1 gain and item 3 z for hands 1, 2
and 3; the positive calls; the draw-positive counts of the twelve hand-item cells and their range;
hand 2's item 1 below every size-matched draw (exact yes/no); hand 2's item 1 without quire M and its
range with it (ZL); the cell page, word, line and pair counts; the exploratory calls (item 1 mixed,
item 3 shared). Other numbers of the report are compared and listed as not deciding.

## Decision rule (from the issue)

supported if every deciding value matches and the call follows; refuted if one fails under the reviewed
convention, with a concrete case; undecided if a check cannot run. A check that fails only because its
tolerance was set too tight still counts as failing.

The rule-level call: T689 reports both items as descriptive only because neither has a plant in its
history. This is checked against the T219, T225 and T333-T335 task rows.
