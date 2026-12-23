# T1288 plan: recount of T807's slot counts

Issue #891. Scope: T807's slot counts. The per-finding audit of 894 findings,
its flags and its inventory totals are out of scope.

## Already seen before this file

A format check of `ZL3b-n.txt` printed 817 bracket groups (814 with two
choices, 3 with three) and the locus-type tallies. Those three group numbers are
therefore not blind. A search of `findings.csv` for upstream studies printed
the rows F128, F296, F337, F433, F520-F524, F763, F876, F878, F884, F893.
Read in T807: `plan.md`, `README.md`, F897. No T807 or T792 script, table or
log.

## What is counted, and the steps

Input: `dl/ivtff/ZL3b-n.txt` (SHA-256 printed by the script). Standard library,
one process, `nice -n 10`, `python3.14 -I -B`.

1. Loci are lines `<page.n,@Tx> text`. Drop `<!...>`, `<%>`, `<$>`. `<->` and
   `<~>` separate words. `.` and `,` separate words. Remove braces, keep their
   contents. A rare-glyph code `@NNN;` and `?` stay in the word.
2. A bracket `[a:b(:c)]` reads as `a` first. Each other choice is applied to one
   group at a time, all others first.
3. A slot is a nonempty word of the first reading. It is touched if it holds
   any part of a group. Count it once. Loci: lines with a group.
4. Positions: all, paragraph (type P), line first, line last, before and after a
   `<->`, either side, paragraph head (first word of a locus with `<%>`),
   head or `@` locus flag, label (type L, all words).
5. Opening frame: type P loci on pages with `$L` A or B and at least one word.
   Opening word = first slot. A pair is two consecutive such lines of one
   paragraph (`<%>` starts one, `<$>` ends it, a new page ends it). A line is
   affected if any single flip changes or removes its opening word; glyph
   exposure compares the first native unit. A pair is affected if either line is.
6. Native units (natural reading): `cth ckh cph cfh ch sh`, a rare-glyph code,
   else one character.
7. Readable labels: type L slots with no `?`. Affected if any flip changes or
   removes the spelling.
8. T409 closers: type L slots, readable, at least two native units, not the
   locus flagged `/` at fRos.110. Class: last unit in `y n r l m s g`. Affected
   if a flip changes class membership or removes eligibility.
9. Other rows of the report (T294, T679, T790, B windows, A/B tokens) are
   recounted from the README's wording as far as it defines them.

## Unstated steps

The blind pass uses the readings above. After it is committed and pushed, T807's
and T792's code and the upstream studies they call may be read. Each step the
plan left open goes to `unstated.csv` with its effect, and the verdict is judged
under the reviewed code's convention. Such reruns are labelled as after the
blind pass.

## Tolerances and deciding rows

No value in scope comes from random draws, so there is no Monte Carlo tolerance.
Integers match exactly. A percentage matches if the recounted ratio rounds to
the printed two decimals.

Deciding: word slots 39,020; touched 809; 2.07%; loci 728; groups 817; label
slots 1,199, touched 70, 5.84%; line-opening words 103 of 4,023 (2.56%) and
glyphs 30 (0.75%); paired opening words 166 of 3,311 (5.01%) and glyphs 49
(1.48%); readable label spellings 59 of 1,159 (5.09%); T409 closers 13 of 1,072
(1.21%). All other rows are reported and do not decide.

## Decision rule

supported: every deciding value matches. refuted: one fails under the reviewed
code's reading, with a concrete case. undecided: a deciding check cannot run.
