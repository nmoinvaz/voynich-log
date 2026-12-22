# T979 plan

The rule is the one filed on issue #582. This file fixes what the rule leaves open. It is written
before the gate runs and before the manuscript's top-half count is summed.

## Verdict

* control-failed if any gate check or control fails.
* supported if `R <= .95` and two-sided `p < .01` in both ZL3b and IT2a.
* refuted if `R - 1.96 sd / E > .93` in both.
* Else undecided. "Top richer" is noted for a reading with `R >= 1.05` and `p < .01`.

## Reading

* Inputs: `dl/ivtff/ZL3b-n.txt` and `IT2a-n.txt`. Pages with `$L=A` or `$L=B`, loci of any P type,
  titles (`=Pt`) included.
* `<->` and `<~>` split words. Commas split words. The first alternate reading is taken. Braces and
  apostrophes are removed and their letters kept. Rare-glyph codes (`@nnn;`) stay in the word.
* A line with no words is not a line. A line opens a paragraph if it holds `<%>`.
* A type is the exact cleaned string. Counts run over all P lines of the A and B pages, including
  lines that open a paragraph. A word with `?` is counted in its line's length, never as one-off.
* `p = min(1, 2 min(P(X <= T), P(X >= T)))` on the exact null.

## Gate

* Lines are shuffled among the positions of their stratum (page by word count, the middle line in
  none) before anything is summed. Only margins are read from the real order.
* Plant, as the coordinator approved before the gate ran: `round(.10 T)` of the shuffled copy's top
  one-off words, chosen at random, each trade places with a common word (type count 2 or more, no
  `?`) drawn at random from the bottom lines of the same stratum. Type counts, line lengths and `E`
  stay and `R` falls to about .90. Replacing the words instead would also lower `E` and leave `R`
  at .947.
* The rule is applied to the planted copy as to any text. A stratum whose one-off counts even out
  stops counting. It takes the same amount from `T` and `E`, so `p` is unchanged and `R` moves by
  about .001.
* Each copy has its own generator: numpy's, seeded with 64 bits from `Random(f'979:{label}')`.

## Controls

* Natural text: `<seg>` or `<p>` content, lowercased runs of letters. The ZL3b A and B pages in file
  order give the layout. Stretch `i` of 10 starts at `i * ((words - layout) // 10)`. One-off is
  counted within the stretch.
* A natural call is `p < .01` with `|R - 1| >= .05`.
* Timm: each text is cut into pages of 29 lines, the short last page kept. Line 1 of a page is
  left out of the halves and counted for types. One-off is counted within the text.

## Beside

* "A and B apart" keeps the pooled one-off counts and sums one language's pages.
* "Paragraph last lines dropped" drops lines with `<$>`, "drawing-gap lines dropped" lines with
  `<->` or `<~>`, both before the page is halved. Counts are unchanged.
* "Page thirds" compares the first and last `floor(n/3)` lines.

## Against the pilot

The run behind the filed margins and power also dropped paragraph last lines. The rule's text drops
only lines that open a paragraph, and it is followed. The pilot's selection is the "paragraph last
lines dropped" row. Margins, which say nothing about which lines are on top:

| reading | lines kept | strata | top words | E | sd / E |
|---|---|---|---|---|---|
| ZL3b | as the rule says | 406 | 8,749 | 965.7 | 2.08% |
| ZL3b | last lines dropped | 305 | 7,025 | 760.3 | 2.39% |
| IT2a | as the rule says | 398 | 8,507 | 937.5 | 2.09% |
| IT2a | last lines dropped | 304 | 7,075 | 755.2 | 2.36% |

The IT2a row with last lines dropped is the pilot's. ZL3b differs a little from the pilot's
(`E` 775) because the pilot kept apostrophes and deleted `<~>` without a split.
