# T1372 plan: recount of T113 (fixed before any count)

## Read before this plan
Issue #975, the T113 and T110 task rows, findings F110 and F107, the T110 section of
results/t109_112.md, and the T113 section of results/t113_116.md. The issue places the T113
section in results/t109_112.md, which has none. No script or other output of T113 or T110 was
opened.

## What is counted
A unit is a Voynich line, or a piece of Greek prose between marks, with 3 or more words.
Over all words of the kept units:

- first info = I(first symbol of the word; word is first in its unit) / H(word is first)
- last info = I(last symbol of the word; word is last in its unit) / H(word is last)

Plug-in entropies from counts, shown as a percent with one decimal. No shuffle, no correction.
Also counted: the number of units.

## Parse steps
Voynich (dl/ivtff/ZL3b-n.txt):
1. Page language is $L in the page header (A or B).
2. Paragraph loci only (locus type starts with P).
3. Remove <! ...> comments; <-> and <~> break words; remove other <...> tags.
4. [a:b] keeps the first reading. Braces are removed and their letters kept. Apostrophes are
   removed. @nnn; codes become one unknown symbol "*".
5. Words split at "." and ",". A word containing "?" is kept, "?" being a symbol.
6. One EVA character is one symbol.
7. Second loader, reported beside the first: letters inside {...} are deleted.

Greek (dl/herodotus/herodotus.xml, dl/dioscorides/dioscorides.xml):
1. Text of the TEI body, without note, head, bibl and app apparatus (rdg) elements.
2. NFD, drop combining marks, lowercase. A word is a run of letters; final sigma stays distinct.
3. Sentence marks: . ; : ! ? and the Greek question mark and raised dot. The comma mode adds ",".
4. Units run across element boundaries and end only at marks.

## Tolerances
- Unit counts: exact.
- Info percents: match to the last printed digit (round to 0.1).
- Draw-based values: none are printed. If the reviewed code turns out to draw any, the value
  matches within 4 sqrt(SE_target^2 + SE_own^2) plus half the last printed digit, with
  SE_target = SE_own sqrt(own draws / target draws) when not reported; at 0, 1 or the floor,
  SE = sqrt(pbar(1-pbar)/n), pbar = (hits_target + hits_own + 1)/(n_target + n_own + 2).

## Deciding rows
The 18 values of the T113 table (units, first info, last info for Voynich A, Voynich B,
Herodotus sentences, Herodotus clauses, Dioscorides sentences, Dioscorides clauses) and the call.
The F110 numbers repeat these and are checked too. T110's table is not part of the hypothesis
and is not checked.

Call, per the T113 row: a prose row is sense-unit-like if first and last info are each at least
half the Voynich A values, unlike if both are below a quarter. F110 logs "undecided": the clause
rows meet the last-info bar and miss the first-info bar.

## Decision
supported if every deciding value matches and the call follows; refuted if one fails under the
reviewed code's convention, with a concrete case; undecided if a check cannot run. Steps left
unstated are listed in unstated.csv and judged under the reviewed code's convention. Where the
logged values need {...} deleted, judge under that loader and report the other beside it.
