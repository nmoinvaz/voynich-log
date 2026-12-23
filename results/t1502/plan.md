# T1502 plan: recount of T053

Written before any count.

## Sources read before this plan

results/t053.md, results/t051.md, the T053 and T051 rows of tasks.csv, finding F047, issue #1105,
and the module docstrings (no code) of the two reviewed scripts. Neither docstring says more than
the task rows about the distance.

## Counts

1. Voynich: dl/ivtff/ZL3b-n.txt. Sections by page header: Bathing B is $I=B $L=B, Stars B is $I=S
   $L=B. All locus lines of those pages in file order. Comments and tags removed, drawing gaps split
   words, `[a:b]` takes the first reading, braces dropped with their letters kept, `@nnn;` removed,
   `.` and `,` split words.
2. Books: GEN, PSA, ISA, JER from Latin.xml, Italian.xml, Vietnamese.xml; verse text, lowercased,
   words are runs of letters and combining marks.
3. Timm: the given file without `#` lines, split on white space.
4. Chunks: consecutive 2,500 words from the start, remainder dropped, at most 8 chunks (read off the
   report: every book has 7 pairs).
5. Distance (unstated, a guess): undirected adjacency network of the chunk's 100 most frequent words,
   edge weight the number of adjacencies, no self-loops; eigenvalues of the normalized Laplacian,
   sorted; distance is the mean absolute difference between the two sorted spectra.
6. Row values: pair count, median, minimum, maximum over consecutive pairs.

## Tolerances

- Chunk pair counts: exact.
- Distances, medians, minima, maxima: equal when rounded to the printed digits (4 decimals in the
  report, 3 or 4 in F047). There are no draws.
- Yes/no calls: exact.

## Deciding rows

Every pair count, median, minimum and maximum in the t053.md table (15 texts); the two summary lines
of t053.md (both calls, the language minimum, the Timm range); every number in F047; the verdict
"refuted" under T053's rule. Section word counts from t051.md are context and do not decide.

## Decision

supported: every deciding value matches and the call follows. refuted: one deciding value fails under
the reviewed code's conventions, with the case named. undecided: a check cannot run. The blind pass
does not decide; values are judged under the reviewed code's conventions for unstated steps. If they
reproduce only with an older loader, judge under that loader and report the committed loader too.
