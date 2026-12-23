# T1387 plan: recount of T138's paragraph-final endings

Written before any count. Inputs read: issue #990, the T138 section of
results/t138_141.md, T138's row in tasks.csv, finding F136. Data:
dl/ivtff/ZL3b-n.txt. No t138 script has been opened.

## What is counted

For Currier A and B separately: paragraph-final words and other line-final
words, their last two glyphs, endings with 20 or more paragraph-final uses,
counts, shares, ratio of shares, one-sided Fisher p (greater in paragraph-final)
and p times the number of endings tested in that language, capped at 1.
An ending is a closing form if ratio >= 1.5 and adjusted p < .001.

## Parse steps (blind pass)

1. A page header `<fNN> <! ... $L=A ...>` sets the language; pages without
   $L=A or $L=B are left out.
2. Only paragraph loci are read (locus type starting with P). Lines starting
   with # are comments.
3. A line is paragraph-final if it holds `<$>`; every other paragraph line
   gives an "other" word.
4. `<!...>` comments and `<%>`, `<$>` are removed; `<->` and `<~>` separate
   words; any other `<...>` is removed.
5. `[a:b]` takes the first reading. `{` and `}` are removed, letters kept.
   `@nnn;` codes become one unreadable glyph. Apostrophes are removed.
6. Words split on `.`, `,` and spaces. The line's word is its last word.
7. A glyph is one EVA character, lower-cased.
8. A line whose last word holds anything but letters (`?`, `@` codes) gives no
   word. A word of one glyph has no last-two ending and is left out.

A step the report leaves unstated is listed in unstated.csv once T138's code is
read, and the numbers are judged under that code's convention. If the logged
values need the loader as it ran when logged ({...} letters deleted), they are
judged under it and the committed loader's values are reported beside them.

## Tolerances

No value here is draw-based. Every value is exact and must match to its last
printed digit:

| value | tolerance |
|---|---|
| counts | equal |
| shares (one decimal percent) | equal after rounding to one decimal |
| ratios (two decimals) | equal after rounding to two decimals |
| p and p x endings (two significant digits) | equal after rounding to two significant digits; a printed 1 means >= .995 |
| F136's adjusted p .008 | equal after rounding to three decimals |
| "under 1e-6", "under .001" | the inequality holds |

## Deciding rows

All of these decide: every cell of the eight rows of T138's table; the set of
endings tested in each language (A: -in, -dy; B: -dy, -in, -ey, -am, -al, -or);
every number in F136; the calls (B's closing forms are -in and -ey; A has none).
F136's "crowded-line form" refers to other findings and is not recounted.

## Decision rule (issue)

supported: every deciding value matches and the calls follow. refuted: one
fails under the reading above, with a concrete case. undecided: a check cannot
run.
