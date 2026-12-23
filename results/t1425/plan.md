# T1425 plan: recount of T124

Written before any count. Sources: the T124 section of results/t123_126.md, T124's row in
tasks.csv, F121, and issue #1028. Data: ZL3b-n.txt.

## Parse (blind reading)

1. Take loci of paragraph type (P0, P1, Pb, Pc, Pt and the like) on pages with $L=A or $L=B.
2. Delete comments `<!...>` and the marks `<%>` and `<$>`. `<->`, `<~>` and other in-line marks
   separate words.
3. `[x:y]` takes the first reading. `{...}` keeps the letters inside. `@NNN;` is one glyph.
4. Words are split at `.` and `,`. Other characters that are not letters are dropped.
5. A word with `?` is dropped from the count, but it keeps its place in the line.
6. Lines with 3 or more words count. Last = final word. Middle = every word but the first
   and the last.
7. Length is in glyph units: cth, ckh, cph, cfh, ch and sh count one each, any other letter
   one. EVA letter length is computed as the second unit.

## Measure

Over the pooled last and middle words of a language: I(length; position) / H(length),
plug-in estimate, no correction, no shuffle. Printed as a percent to 2 decimals.

## Tolerances

| Row | Kind | Tolerance |
|---|---|---|
| lines A, lines B | count | exact |
| share A, share B | share | equal at the printed 2 decimals of a percent |
| F121 share A, share B | share | equal at the printed 2 decimals of a percent |

T124 has no draw-based value in this section, so no SE rule applies. If the reviewed code
turns out to use draws, each such value is judged within 4*sqrt(SE_target^2 + SE_own^2) plus
half the last printed digit, with the pooled SE at 0, 1 or the floor, as the issue states.

Macer, Dante and both Latin cuts are out of scope and taken as printed.

## Deciding rows and rule

Deciding: lines A, lines B, share A, share B, and the call. The call is read from T118/T124's
rule: verse-like if A and B are both at least half of Macer's 1.33%, unlike if both are under
a quarter (0.3325%).

- supported: every deciding row passes under the reviewed code's conventions.
- refuted: a deciding row fails under that reading, with a concrete case.
- undecided: a check cannot run.

Unstated steps are settled by the reviewed code only after the blind pass is pushed. If the
logged values need the loader as it ran when logged ({...} deleted), they are judged under it
and the committed loader's values are shown beside them.
