# T1573 plan: recount of T108 (chant repeat screen without recitation)

Written before any count. Sources read: results/t108.md, the T003 report
(scripts/datatypes_screen_result.md), the T108 and T003 rows, F103 and F003, the issue,
the Cantus README and header line, and the docstrings only of scripts/datatypes_screen.py
and scripts/repeat_screen.py. No t108 script or output, vx.py or mx.py was opened.

## What is counted

Data in ~/Source/voynich-log/dl: cantus/csv/chant.csv and ivtff/ZL3b-n.txt.

Chant:
1. Rows with a non-empty volpiano field, sorted by (source_id, folio, sequence as a number),
   file order on ties.
2. Words split at three or more hyphens, syllables at two, neumes at one.
3. Notes are 8 9 a-h j-s. Liquescents ( ) A-H J-S count as the same pitch
   (9 8 a-h j-s). Everything else (clefs, accidentals, barlines, breaks) is ignored.
4. A sung word is the string of notes in one word; a neume is one hyphen-free group.
   Groups without notes are dropped.
5. Merged coding: within each chant, a note equal to the note before it (across any
   boundary) is deleted; groups left empty are dropped. Nothing merges across chants.
6. The first 600,000 units of each coding.

Voynich: paragraph loci (type P) of ZL3b, split by the page's $L value A or B. Comments and
<...> tags removed, <-> a word break, [x:y] read as x, braces removed with their letters
kept, split at . , and spaces, words with ? dropped. A second run deletes the letters inside
braces (the older loader).

Measure: pages are consecutive 300-unit blocks (the short last page kept). For lag k = 1..10,
observed = pairs k apart with equal units, inside a page. Expected = the same count after
shuffling each page, taken as its exact expectation (sum over pages of (n-k) times
sum c(c-1) / (n(n-1))). Ratio = observed / expected. The third column is the mean of the
eight ratios of lags 3 to 10.

Bar: 0.85 times the lower of Voynich A and B, per column, unrounded. A coding passes if all
three ratios are at or above the bar.

## Tolerances

- Unit counts and pass/fail: exact.
- Ratios and bars: draw-based if the target's code shuffled. Tolerance
  4 * sqrt(SE_target^2 + SE_own^2) + 0.005. SE_target = sd / sqrt(D), where sd is the standard
  deviation of the ratio over 200 page shuffles of my own stream and D is the draw count the
  target's code ran (D = 1 until the code is read). SE_own = 0 for the exact expectation; after
  the code is read, if I adopt its seeded shuffle, the same formula with my D. For the bars the
  sd is 0.85 times that of the Voynich text that sets the bar.
- If the target's code turns out to use an exact expectation, ratios must match to the
  last printed digit.

## Deciding rows

Every number and pass entry in results/t108.md (bar line and six table rows) and in F103.
The T003 report's rows are shown beside and do not decide.

## Decision rule

supported if every deciding value matches and the outcomes follow (unmerged sung words pass,
both merged codings fail at lag 1 while lag 2 and lags 3-10 stay above the bar); refuted if a
deciding value fails, with the case named; undecided if a check cannot run. Steps the report
and task row leave open are judged under the reviewed code's convention, read after the blind
counts are committed, and listed in unstated.csv.
