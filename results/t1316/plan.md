# T1316 plan: independent recount of T407

Written before any count. Inputs read so far: issue #919, `results/t407/t407.md`, T407's row in
`tasks.csv`, finding F431. No T407 or T190 script or log has been opened.

## Parse (first pass, ZL3b-n and IT2a-n from `~/Source/voynich-log/dl/ivtff`)

1. Page language from `$L=` in the page header. A+B is the pages with `$L` A or B.
2. Keep loci whose type starts with `P`. A paragraph opens at `<%>` and closes at `<$>`.
3. Remove `<! ...>` comments. `<->` and `<~>` separate words, as do `.` and `,`.
4. `[a:b]` takes the first reading, braces are dropped, `@nnn;` is one glyph.
5. A word holding `?` keeps its slot but matches nothing.
6. Keep paragraphs of at least two lines. Their number is the Paragraphs column.

## Count

1. Inner words are all but the first and last word of a line.
2. Reading distance is the index difference in the paragraph's full word stream. Take pairs of
   inner words at distance 3 to 6, on the same line or on adjacent lines (one break).
3. Similar: identical, or Levenshtein distance 1 on transcription characters.
4. Null: for each word index within the line, permute the inner words at that index among the
   paragraph's lines. 100 draws. Expected is the mean similar count over draws, pooled over
   paragraphs, for each class.
5. D = ln(same obs/exp) - ln(across obs/exp).
6. 95% CI: 500 resamples of paragraphs with replacement, percentile 2.5 and 97.5.
7. Rows: ZL and IT2a, each A+B, A, B.

Fixed seed. Python 3.14 standard library, one process, nice 10.

## Tolerances

- Paragraph counts: exact.
- Draw-based values: |T407 - recount| <= 3 SE + 0.0005. The 0.0005 is half the last printed digit.
  - Same and across obs/exp: SE from the spread of the 100 draw counts (delta method).
  - D: SE from the same draws, with the covariance of the two counts.
  - CI bounds: SE of the percentile, from 1000 resamples of the 500 bootstrap values, added in
    quadrature to D's shuffle SE.
- `checks.csv` also says whether each value passes without the 0.0005.

## Deciding rows

Every manuscript value in T407's table (six rows: paragraphs, same, across, D, both CI bounds),
the manuscript numbers in F431 (repeats of the same values), and the task row's rule applied to the
recount: units if D >= .10 and lower CI > 0 in ZL and IT2a A+B; not units if the CI includes 0 in
both; otherwise undecided. Latin and planted rows are out of scope.

## Decision

- supported: every deciding value matches.
- refuted: one deciding value fails under the reviewed code's convention, with a concrete case.
- undecided: a check cannot run.

Where T407 leaves a step unstated, the first pass uses the reading above. After the first pass is
committed and pushed, T407's and T190's code is read, each difference goes to `unstated.csv`, and
the rows are judged under the reviewed code's convention. Tolerances do not change.
