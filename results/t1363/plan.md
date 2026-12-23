# T1363 plan: recount of T237

Written before any count. Sources read: results/t237.md, T237's row in tasks.csv, finding F365,
issue #966, the header of dl/ivtff/ZL3b-n.txt, the tags of the Pliny XML and dl/pliny/SOURCE.md.

## What is counted

For layouts A and B (Currier language), for ZL3b and for Pliny: pages, burst pages (names for the
Voynich), burst pages per 100, max robust z.

## Parse steps

1. ZL3b-n.txt. A page is a `<fNN>` header; its layout is `$L`. Pages with no `$L` are left out.
2. Keep paragraph loci only (locus type P).
3. Remove `<!...>` comments, `<%>` and `<$>`. `<->` and `<~>` separate words.
4. `[a:b]` takes the first reading. Braces are dropped, their contents kept. `@NNN;` stays as one
   sign.
5. Split on `.`, `,` and white space. Every nonempty piece is a token, `?` included.
6. Keep pages with 50 or more tokens, in file order. A and B are separate sequences.
7. Pliny: body text of books 20-27 (SOURCE.md), without note, bibl and head elements. Lowercase.
   A word is a maximal run of letters.
8. Pliny pages: consecutive words from the start, with the token counts of the Voynich pages of
   that layout. Each layout starts at the first word.
9. Novelty of a page: tokens that are the first use of their type in the layout's sequence of
   kept pages, over the page's tokens.
10. Residual: novelty minus the median novelty of up to 4 pages before and 4 after, the page
    itself excluded.
11. Robust z: residual / (1.4826 * MAD), MAD = median |residual - median residual| over the
    layout's pages. Burst page: z >= 3. Rate: 100 * burst pages / pages.

## Tolerance

Every value is exact and must match to its last printed digit. No value is draw based.

## Deciding rows

| Row | T237 |
|---|---|
| Voynich A pages, burst pages, per 100, max z | 109, 5, 4.6, 4.2 |
| Voynich A burst page names | f1r f17r f58r f87v f96v |
| Voynich B pages, burst pages, per 100, max z | 81, 2, 2.5, 3.2 |
| Pliny A pages, burst pages, per 100, max z | 109, 0, 0.0, 2.9 |
| Pliny B pages, burst pages, per 100, max z | 81, 3, 3.7, 3.5 |
| Calls | positive passes A and B; A bursts; B smooth; supported |

The window hybrid, Timm and jump rates are taken as T237 prints them. F365's statements on the
section and hand of the five A pages are checked against `$I` and `$H`, not deciding.

## Decision

Calls: the positive passes in a layout if the jump rate exceeds all three smooth rates. Bursts if
the Voynich rate exceeds all three and is at least half the jump rate; smooth if at or below their
median. Supported if a layout shows bursts; refuted if both are smooth; else undecided.

Verdict of the recount: supported if every deciding value matches and the call follows; refuted if
one fails under the reviewed code's convention, with a concrete case; undecided if a check cannot
run.

A step the plan or report leaves unstated is fixed above by the most natural reading. After the
blind counts are pushed, the reviewed code is read, each such step is listed in unstated.csv and
the numbers are judged under its convention.
