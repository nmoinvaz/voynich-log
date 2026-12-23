# T1048 plan: does an independent recount reproduce T793's drawing-gap agreement?

Written before any count. Only file formats were inspected (head of each edition, and
one raw `grep -c '<->'` of ZL3b that returned 627 lines in any locus type; that is not
a study count).

## Hypothesis

T793's counts follow from its stated rule when recomputed without its code:

* T721's pair set has 452 adjacent line pairs on ZL3b.
* Earlier ZL editions (1b, 1c, 1r, 2b, 3a) place the first usable gap at the same word on
  449 to 451 of the 452 pairs.
* IT2a marks a gap on 600 of 616 ZL P lines with a gap, and puts the first usable gap at
  a different word or none on 149 of 452 pairs (33%).
* CD2a changes 66% (298 of 452).

## Inputs

* ZL3b, IT2a, CD2a, RF1b-e, RF1b-er, FG2a, GC2a, VT0e from `dl/ivtff`, sha256 checked
  against T793's `sources.csv`.
* ZL 1b, 1c, 1r, 2b, 3a downloaded from voynich.nu into `dl/t1048_zl/`, sha256 checked
  against the same file (see `sources.md`). Treated as data only.

## Sources of the rule

Stated: `results/t793/README.md`, `results/t793/plan.md`, and T721's plan for the pair
definition. The #396 text is not reachable from this sprite (no credentials), so its
rule is taken from what T793's plan quotes of it. This is itself reported.

## Rule as I will implement it (reading A, plain)

1. Lines: loci whose type field starts with `P` (e.g. `@P0`, `+P0`, `*P0`, `=Pt`, `+Pb`).
   Key = folio panel (text before the first `.` in the locus) plus numeric line.
2. Line text: drop `<...>` comments and markup, first alternative of `[a:b]`, keep the
   contents of `{..}`, keep `<->` and `<~>` as gap marks. Words are the nonempty pieces
   between `.` and `,`. Unreadable (`?`) and numeric (`@NNN;`) pieces are slots.
3. First usable gap: the first `<->` that has at least one word piece on each side of it
   in the line. Word offset = number of nonempty words wholly or partly left of the mark.
4. Pair set: consecutive numeric lines n and n+1 on one panel, both P lines, both in the
   same paragraph (lower line is not a paragraph start `@` or `*`; upper line is not `=`),
   both with a first usable gap in ZL3b. Expect 452.
5. For each pair and edition: look up both loci by key in the edition.
   * Missing: either locus absent from the edition.
   * Lost: both present, a member has no first usable gap.
   * Moved: both have one, a member's word offset differs from ZL3b's.
   * Same: otherwise.
   Changed = Moved + Lost (Missing is outside the denominator for the percentage as in
   T793's table: Changed / 452 for ZL and IT2a, CD2a quoted over 452 as well).
6. Gap mark: literal `<->`. `<~>` is inventoried but is not used.

## Reading B (reviewed-code convention)

Any step above that the plan leaves open (glyph units `cth ckh cph cfh ch sh`,
apostrophes, `[a:b]` and `{..}` markup, commas, `<->` against `<~>`, fRos, what "usable"
means, what "paragraph" means for pairing) is filled in after the first run by reading
`scripts/t793_gaps.py` and the pair code T721 reused, and the recount is rerun under
those conventions. Each such step goes into the unstated-steps table of README.md.
Reading A is the precursor; the verdict is judged under reading B. The change from A to B
is declared as post-hoc and shown, not hidden.

## Favors and refutes

* Favors T793 over the strongest alternative (its numbers were produced by a code
  path that also encodes undocumented choices): the plain plan text reproduces its
  counts with at most the declared convention fills.
* Refutes: a count that differs under reading B, given with a concrete case (file:line).

## Decision rule

* supported: under reading B, all of these match exactly
  * 452 pairs on ZL3b;
  * 616 ZL3b P lines with `<->`, and IT2a marks a gap on 600 of them;
  * earlier ZL Same counts (449 for 1b and 1c, 451 for 1r, 2b, 3a) and Moved 3, 3, 1, 1, 1;
  * IT2a Same 303, Moved 137, Lost 12 (149 changed, 32.96%);
  * CD2a Same 80, Moved 89, Lost 209, Missing 74 (65.93%).
* refuted: any of these fails under reading B, with at least one concrete case.
* undecided: a check cannot run (an input is absent or a convention cannot be recovered).
* Secondary rows (RF1b-e, RF1b-er, FG2a, GC2a, VT0e) are reported in checks.csv but do
  not change the verdict.

## Controls (run before the real count)

Synthetic lines checked against hand-written answers: offset drift from a space before the
gap, first gap skipped when at the line edge, `[a:b]` first alternative, `{..}` contents,
`<~>` ignored, a missing line, lost gap, moved gap, a paragraph start excluded from pairing.
Controls are expected to fail if the counter is wrong; a failed control stops the scoring.

## Determinism

Standard library only, no random draws, sorted output. Two runs must be byte-identical.
