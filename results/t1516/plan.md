# T1516 plan: recount of T673

## The pass is not blind

The runner meant to print only the description at the top of
`early/2026-12-18-scratchpad/base60.py`. The file has a `#` comment header and
no quoted docstring, so the print command ran to the end of the file. The whole
script was read before any count. It was not imported or run.

The counts below are written from that reading. They test that the logged
numbers follow from the script's stated steps in separate code on named inputs.
They do not test whether a reader without the script reaches them.

## Counts

For each text: words, types, share of types seen once, top-10 and top-60 share,
glyphs per word, distinct glyphs, H1 (glyph entropy), H2, same word twice.

H2 = entropy of adjacent glyph pairs inside words minus H1. Same word twice =
adjacent equal words over the word count.

Parse steps:

- Voynich: `dl/ivtff/ZL3b-n.txt`, latin-1, lines starting `<f`, text after the
  first `>`. Delete `{...}` and `<...>`. Replace `[a:b]` by `a`. Split on space,
  `.`, `,`, `=`, `-`, `!`. Keep words that are all a-z. N = word count.
- Latin: `voynich_phase28/data/source_texts/latin.txt` of the research archive,
  lower case, runs of a-z, first N.
- Tables: day 1, 2, ... of a mean motion (sun 0;59,8,19,37, moon 13;10,35,1,15
  degrees a day, modulo 360); row = day mod 60, day // 60 mod 60, degrees // 60,
  degrees mod 60, four fraction digits truncated. Sine: angle 0;1 to 90;0 by
  one minute, value 60 sin rounded to 1/60^3; row = degrees, minutes, integer
  part, two fraction digits.
- Styles: one sign per digit; tens letter plus units letter with one zero sign;
  tens wedges then unit wedges with one zero sign.
- Digit = word takes each digit; whole number = word joins the first two digits
  of a row into one word and the rest into another. Each stream stops at N words
  or at the end of the table.

Beside the judged loader, the Voynich row is also counted with brace letters
kept (`{ab}` read as `ab`). That column does not decide.

## Tolerance

No value is drawn. Every value must equal the logged one to its last printed
digit.

## Deciding rows

- Voynich and Latin: words, types, top-10 share, H2, same word twice.
- Across the 18 tables: lowest and highest top-10 share and H2; lowest and
  highest types when a digit is a word; lowest and highest types and seen-once
  share when a whole number is a word.
- The call: Voynich and Latin both lie inside the table ranges of top-10 share
  and H2.

Every other cell of the report is compared and does not decide.

## Verdict rule

The issue's rule: supported if every deciding value matches and the call
follows; refuted if one fails; undecided if a check cannot run. The blind pass
cannot run for this runner, so the verdict is undecided whatever the counts
show. The match table is reported as a non-blind replay.
