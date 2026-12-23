# T1315 plan: recount of T404 (words split across line breaks)

Written before any count. Read so far: issue #918, results/t404/t404.md, T404's tasks.csv row,
F428 (grep also showed F500, F1079 and STRUCTURE.md lines 42 and 239), and the raw IVTFF files.
No T404 or T190 script, log or output other than t404.md.

This run is on macOS with Python 3.14, not on the runner the issue names.

## Parse (first pass, blind)

1. Files: dl/ivtff/ZL3b-n.txt and IT2a-n.txt, read as latin-1.
2. Page header `<fNNN> <! ... $L=A|B ...>` gives the page's section. "A+B" is the pages marked A or B.
3. Loci of type P* only (P0, P1, Pb, Pc, Pr, Pt), in file order.
4. A paragraph starts at `<%>` and ends at `<$>`. A break is a pair of consecutive P lines of one
   page inside one paragraph (the first has no `<$>`, the second no `<%>`).
5. Text: `<->` is a word break; other `<...>` tags are dropped; `[a:b]` takes a; braces are
   dropped; `@NNN;` stays as one unknown sign. `.` and `,` both separate words.
6. A break is counted if both lines have a word and neither the last word of the first line nor the
   first word of the second contains `?` or `@`.

## Counts

- Mid-line vocabulary: words at positions other than first and last of a P line, seen at least twice,
  taken from the pages of the row being scored (A+B, A or B).
- Joined: share of counted breaks whose last word + first word is in that vocabulary.
- Null: for each break, the first word is re-drawn, independently and uniformly, from the first words
  of the counted breaks' second lines on the same page, other than the true second line. A page with no
  other such line keeps the true word. 1000 draws, seed 1315. Null = mean share; excess = joined -
  null; z = excess / sample standard deviation of the 1000 shares.
- Diagnostic, not deciding: the exact expectation of the null share.
- Six rows: ZL3b and IT2a, each A+B, A, B.

## Tolerances

- Exact (line breaks; joined share): equal at T404's printed precision (integer; 4 decimals).
- Null and excess: |T404 - recount| <= 3 * s / sqrt(1000) + 0.00005 (half the last printed digit),
  s = standard deviation of my 1000 shares.
- z: |T404 - recount| <= 3 * sqrt((1 + z^2 / 2) / 1000) + 0.05 (half the last printed digit).
- F428 values are the same quantities at the same or coarser precision and take the same tolerances.
  "z -0.3 to -1.5" is the minimum and maximum over the four A and B rows.

## Deciding rows and rule

- Deciding: line breaks, joined, null, excess and z of the six manuscript rows; F428's restatements
  of them; T404's verdict under its own rule (no split words if z < 2 in ZL and IT2a on A+B).
- Not recounted, not deciding: the two Latin rows and F428's Latin numbers (out of scope). F428's
  "a habit of about 1% would show" rests on them and is not checked.
- supported if every deciding value matches; refuted if one fails under T404's convention, with a
  concrete case; undecided if a check cannot run.
- After the first pass is pushed I read T404's and T190's code, list every unstated step in
  unstated.csv with its effect, and judge under that code's convention with the same tolerances.
