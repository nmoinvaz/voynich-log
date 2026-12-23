# T1347 plan: recount of T754

Written before any count. Read so far: issue #950, results/t754/tables.md and gate.md, the
T754 row of tasks.csv and F850.

## What is counted

For ZL3b-n and GC2a-n, Currier A and B, with doubtful spaces kept and all joined:

- inventory: doubtful spaces, joins, lines, words, word pairs
- junction MI z and same-glyph z (last glyph of a word, first glyph of the next, same line)
- same-glyph observed over expected
- pooled z as the mean of the A and B z values, the change, the paired page-jackknife SE
- the mean pooled change over 20 copies that join the same number of random gaps per line

## Parse (blind pass, natural readings)

1. Page header `<fN> <! ... $L=A|B ...>` gives the language. Pages without A or B are dropped.
2. Loci of paragraph type (P*) only. One locus is one line.
3. Remove `<!...>`, `<%>`, `<$>`. `<->`, `<~>` are drawing breaks: a space that is never joined.
4. `[a:b]` reads as a. Braces are removed. `@NNN;` is one glyph.
5. `.` is a space, `,` a doubtful space. Empty words are dropped. Lines with no word are dropped.
6. EVA glyphs: cth, ckh, cph, cfh, ch, sh are one glyph each. GC2a: one character, one glyph.
7. A word pair with `?` as either edge glyph is left out of the statistic, not of the inventory.
8. Joined variant: the two words around each doubtful space become one.
9. Null: shuffle word order within each line. z = (observed - null mean) / null SD.
10. Jackknife: leave out one page at a time, the same draws for both variants' replicates;
    SE = sqrt((n-1)/n * sum((d_i - mean d)^2)), d = pooled joined minus pooled as-read.
11. Random joins: in each line, as many random non-drawing gaps as it has doubtful spaces.

Steps the report leaves open may be replaced after the blind pass is pushed by the convention
in the reviewed code. Those go in unstated.csv and the verdict is judged under the code's.

## Tolerances

- Exact counts (inventory): equal.
- Draw-based values (z, change, paired SE, change/SE, observed over expected, random-join
  mean): |T754 - own| <= 4*sqrt(SE_t^2 + SE_o^2) + half the last printed digit of the value.
  - SE_o: SD of the value over 10 equal batches of the own draws, divided by sqrt(10).
    For the random-join mean: SD over the 20 copies / sqrt(20).
  - SE_t: SE_o * sqrt(own draws / target draws); target draws as set in T754's code.
    For the random-join mean: the SD of the 20 per-copy values in gate.md / sqrt(20).

## Deciding rows

Every value in tables.md (inventory, pooled, by section, observed over expected), every
number in F850's statement and its random-join caveat, and the call.

The call, from the T754 row: "writing" if both halves change by at most 1 paired SE in both
readings; "readers' choice" if either half shrinks by more than 2 SE in both readings; else
"mixed".

## Decision rule

supported: every deciding value matches and the call follows. refuted: a deciding value fails
under the reviewed code's convention, with the concrete case. undecided: a check cannot run.

The gate and the fixture are out of scope.
