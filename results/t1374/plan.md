# T1374 plan: recount of T142 and T146 (#977)

Written before any count.

## Sources

Read: the T142 section of results/t142_143.md, the T146 section of results/t093_094_145_146_148.md,
the T142 and T146 task rows, F140, F156, issue #977. Not opened before the counts are pushed:
t142_143.py, t093_094_145_146_148.py, their imports, T146 logs.
Data: dl/ivtff/ZL3b-n.txt, sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc.
Solver commit at task start: 73d38a1c (not used).

## Parse

1. Skip blank lines and lines starting with #.
2. A page header `<fNN>  <! ... $L=x ...>` sets the page's language. Keep A and B, drop the rest.
3. Keep loci whose type starts with P (P0, P1, Pb, Pc, Pr, Pt). One locus is one line.
4. A line with `<$>` ends a paragraph.
5. Drop `<!...>`, `<%>`, `<$>` and `<@...>`. Turn `<->` and `<~>` into a word break.
6. `[x:y]` reads as x. `{...}` keeps its letters and drops the braces (current IVTFF reading).
7. Split on `.` and `,`. Every non-empty piece is a word, also with `?` or `@nnn;`.
8. Drop lines with no words.

## Counts

T142, per language:
- paragraph-final words: the last word of each line with `<$>`;
- other line ends: the last word of each line without `<$>`;
- per type: count and share in both sets; ratio = the two unrounded shares divided;
- top five types by paragraph-final count, ties by first occurrence.

T146, B only:
- -am stems: the distinct values of word minus `am` over other line ends ending in `am`;
- baseline stems: the same for `ol` and `or`, one pooled set, minus those two letters;
- a stem takes -aiin/-ain if stem+`aiin` or stem+`ain` is a B word that is paragraph-final or not
  last on its line.

## Deciding rows

Every value is exact and must match to its last printed digit (shares 0.1%, ratios 0.01).
No value is draw-based, so no standard-error tolerance applies.

| Row | Value | Logged |
|---|---|---|
| 1 | A paragraph-final words | 234 |
| 2-6 | A daiin, dy, cthy, chor, shy: count, share, other count, share, ratio | T142 table |
| 7-11 | B chedy, shedy, chey, daiin, qokeey: the same five values | T142 table |
| 12 | B -am stems, with -aiin/-ain, share | 138, 65, 47.1% |
| 13 | B -ol/-or stems, with -aiin/-ain, share | 65, 34, 52.3% |
| 14 | the two unrounded T146 shares | 0.47101449275362317, 0.5230769230769231 |

The F140 and F156 numbers are among these rows. Each listed type must also be among the five
highest counts of its language (a tie at fifth place passes).

Calls:
- A: undecided (top share >= 10% but ratio < 3).
- B: refuted (top share < 5%).
- T146: refuted (-am share is not 15 points or more above the baseline).

## Decision

- supported: every deciding row matches and all three calls follow;
- refuted: a row fails under the deciding reading, shown with a concrete case;
- undecided: a check cannot run.

The deciding reading is the parse above, except where the reviewed code, read after the counts are
pushed, takes another convention on a step the report and task rows leave open. Those steps go in
unstated.csv. If the values reproduce only with the loader as it ran when T142 and T146 were logged,
judge under it and report the committed loader's values beside them.

## Variants reported beside the primary (never chosen by fit)

Each changes one step: `{...}` letters deleted; `,` not a break; `<->` not a break; P0 and P1 only;
words with `?` or `@` dropped; line-final in T146 including paragraph ends; "mid-line" excluding the
first word; stems counted as tokens.

## Run

python3.14 -I -B, standard library, one process, nice -n 10. Two runs, compared with cmp.
