# T1364 plan: recount of T131 and T136 (written before any count)

Sources read: issue #967; results/t130_133.md lines 8-15; the T136 section of results/t135_137.md;
the T131, T136 and T092 rows of tasks.csv; F129 and F134 in findings.csv.
Data: ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt, sha256
bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc. Python 3.14, standard library,
one process, nice -n 10.

## Parse, first pass

1. A page header `<fN> <! ... $L=B ...>` sets the page's Currier language. Keep pages with L=B.
2. A locus line `<page.n,xTt> text` is a paragraph line if the type T is P (any subtype).
3. A line is paragraph-final if its text holds `<$>`. All other paragraph lines are "other".
4. Text cleaning: join IVTFF continuation lines; `<!...>` comments removed; `<->` and `<~>` become
   word breaks; remaining `<...>` tags removed; `[a:b]` takes the first reading; `{` `}` dropped,
   contents kept; `@nnn;` is one glyph; `'` dropped.
5. Words: split on `.`, `,` and white space; empty tokens dropped. Unreadable `?` stays as a glyph.
   A line with no words is dropped.
6. The last word ends in m if its last character is `m`.
7. Word-count bands: <= 6, 7-9, >= 10 words.
8. Glyphs in a line: characters of its words, spaces excluded (`ch` counts 2).
9. Page median: median of glyphs over all the page's B paragraph lines, final and other.
10. Fill = glyphs / page median. Bands: fill < 0.8; 0.8 <= fill <= 1.0; fill > 1.0.
11. Share = lines ending in m / lines. Ratio = final share / other share, from unrounded shares.
12. Call: a band counts if it has >= 30 lines of each kind. The cause (crowding in T131, space in
    T136) explains it if every counted band has ratio 0.75-1.33; otherwise the call is "refuted".

## Tolerance

All values are exact counts, shares or ratios. Each must match to its last printed digit
(shares to 0.1 point, ratios to 0.01). No value is draw-based.

## Deciding rows

- T131 table: for each of 3 bands, final lines, final -m share, other lines, other -m share, ratio.
- T136 table: the same 5 values for each of 3 bands.
- The same numbers as quoted in F129 and F134, including F134's ratio range 0.20-0.64 and its
  25 final lines over 1.0.
- Both calls: T131 refuted, T136 refuted.

## Decision

supported: every deciding value matches and both calls follow, under the reviewed code's convention
for any unstated step. refuted: one fails under that reading, with a concrete case.
undecided: a check cannot run.
