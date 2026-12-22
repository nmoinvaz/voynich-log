# T649 plan: could the scribe choose his line openers?

Issue #258. Written and committed before any T649 text was generated and before the tables' line-start offers were
counted. Generated text only: nothing here reads the manuscript, and the manuscript enters as six target shares.

## The habit

A man copies Latin into cipher at a desk. His tables lie beside the page, and each gives another spelling for the
same letter or pair. He has a feeling for how a line should begin: `y` and `t` look right at the head of a line, `ch`
does not. He looks at what he has already written and leans toward whatever is lacking.

- **The spelling.** At a new line he runs a finger across the tables' columns for the word he must write and takes a
  spelling that begins as he likes. If his first thought already begins that way he writes it.
- **The margin.** Near the end of a line he has the word in hand and the next one in mind, and no more than that. If
  the word in hand fits but the next one will not, he may take the word in hand down to the new line. If the word in
  hand does not fit, he may squeeze it into the margin so that the next one opens the line.

He never adds, drops or changes a word. A running tally of shares stands in for his eye.

## Arms

| Arm | Freedom |
|---|---|
| none | T595 as it is |
| a | any spelling his tables allow for the first word of a line |
| b | the line break moved by at most one word |
| c | both |

Sections A and B, seeds 980 to 984, T595's settings. Only later lines of a paragraph are touched: the first line of
each paragraph is written as T595 writes it. "Word" here is one plaintext unit of the cipher, one or two letters, the
thing the tables spell as a whole. On B one unit can become two written words, or run on into the next.

## The step, exactly

- Shares: of the words on later lines that begin with y, t or ch, the share that open their line, counted over the
  section so far, current line included.
- Distance: the sum over y, t, ch of |running share - target| / target. A glyph with no word yet adds nothing.
- Spelling (a, c): the options are his default spelling and every spelling T549's `options` lists for the word on the
  tables of that quire. He takes the first glyph with the smallest distance. The default stays on a tie. Otherwise he
  draws among the spellings with that first glyph by their card weights. The last-glyph change (m .25) applies after,
  as to any word.
- Break (b, c): judged only when the pen is up. Two outcomes are compared with both words counted: the word in hand
  opens and the next follows inside, or the word in hand stays inside and the next opens. Words inside are counted as
  he would spell them running on. In b an opener is his default spelling, in c the best one his tables offer.
  - Word in hand fits, next would not: he breaks a word early only if that is strictly closer.
  - Word in hand does not fit: he squeezes it in only if that is strictly closer. The next word with the pen up then
    opens a line, whatever it is.
  - Neither is open to him if the word in hand ends the paragraph.
- He does not foresee where his pen will run on without a space.

## Which shares the rule uses

**Later lines of a paragraph** (T632, ZL3b): the only lines he is free on. Overall shares also carry the paragraph's
first line, where the manuscript puts t and avoids y, a separate habit (F708) this scribe has no freedom to follow.
Overall shares are reported beside, with the verdict they would give.

| Section | y | t | ch |
|---|---:|---:|---:|
| A | 228/615 = 37.1% | 79/254 = 31.1% | 79/1886 = 4.2% |
| B | 349/844 = 41.4% | 138/407 = 33.9% | 58/2915 = 2.0% |

## Rule (issue #258)

Medians over the five seeds.

- **Can**: under c all six shares lie within 20% of the target (relative), and the fitted traits are still met.
- **Cannot**: under c the y share stays below half the target in both sections.
- **Partial** otherwise.

"Still met": T595's pair does not hold all 12 T448 traits itself. A trait counts as held when it is in its T448 band
on at least 3 of the 5 seeds. Every trait T595's own texts hold must be held under c. All 12 are listed.

## Controls, run first

1. Arm none equals T595's ten texts (lines and layout) byte for byte.
2. Arm none gives T606's overall y shares, seed by seed (medians 7.3% A, 5.3% B).
3. The targets recomputed from ZL3b with T632's loader equal the table above.
4. Chooser: with made-up spellings that let any word begin with y, t or ch, seed 980, arm a comes within 20% of all
   three targets in each section. If this fails, a "cannot" would say nothing about the tables. These texts are not
   readable and are used for nothing else.
5. Every text of every arm reads back from its tables: T595's `sound` (at least 98.5% of letters, no shared spelling,
   no changed entry edge, no word over its limit). Each chosen opener is also looked up alone and must give back
   exactly the letters it stands for.
6. The scribe's running tally at the end equals the shares counted from the saved text.

A failed control 1 to 4 stops the run. A text that fails 5 or 6 makes its arm control-failed.

## Reported beside, deciding nothing

- How many different first glyphs his tables offer per plaintext word at line starts, and how often y, t or something
  other than ch is among them. This caps what any chooser could do, tally or not.
- Breaks moved early and late, spellings changed, share of later lines opened by y.
- The exact within-line expectation (T632 `expected`) for each share.
- The opening tie (T549 MI z, same-opening O/E), and q above ch with its reverse and exact expectation (T643).
  Nothing here aims at them.
- Arms a and b against the same marks.

## Can the evidence go both ways?

Yes. The tables may offer y often enough or not, and the break gives him up to three words to choose from. The freedom
is generous on purpose. "Can" shows only that his tables allow it, not that he did it, and the targets are handed to
him. "Cannot" is the stronger outcome.

## Abstaining

Seeds are not replaced or added. A text that runs out of plaintext makes its arm control-failed. Anything chosen
after seeing results is labeled exploratory.
