# T1405 plan: independent recount of T156 (detachable line-first glyph)

Written before any count. Python standard library only; one process, nice 10. The reviewed scripts
(`t156_161.py` and imports) are not imported, run or read until the blind counts are written to
`blind/` with sha256 sums in `blind/SHA256`. Nothing is committed (no credentials on this sprite);
the blind files' hashes and mtimes stand in for the commit.

## Hypothesis
T156's Voynich rows follow from its stated rule: on lines 2 on of each ZL3b paragraph, dropping the
first glyph of line-first words leaves a word found mid-line more often than the same drop on
mid-line words with that opening glyph (pooled A 84.8 vs 77.1%, B 86.1 vs 75.0%), and within 10
points of ordinary words (A 80.6%, B 86.7%); per opening glyph the gaps are small or nil in B.
The Latin flourish control is taken as printed and not recomputed.

## Favors / refutes
- Supported: every deciding value below matches to its last printed digit and the calls follow.
- Refuted: one deciding value fails under the reading that best reproduces the rest, with a
  concrete case.
- Undecided: a check cannot run.
No count here is draw-based (Fisher tests are exact), so there is no Monte Carlo tolerance.

## Rule as I read it (blind pass)
1. ZL3b-n.txt, pages with `$L=A` or `$L=B`; text loci of type P only (`@P`, `*P`, `+P`, `=P`).
2. Paragraph starts at a `<%>` marker or a `*` locus or a page change; lines 2 on of a paragraph.
3. Tags `<...>` removed; `.` and `,` and `<->` split words; word = letters only.
4. Glyph units: `cth ckh cph cfh ch sh` one glyph each, any other letter one glyph.
5. Line-first word = first word of line 2 on; mid-line = every other word of those lines.
6. Vocabulary = set of mid-line words of that language. Line-first word counts as "rest is a word"
   if its glyphs minus the first are a non-empty word in the vocabulary. Same drop for mid-line.
7. Mid-line comparison group: mid-line words whose opening glyph is one that opens a line-first word
   (adjusted after seeing counts only where the stated n cannot be reached; each adjustment is
   listed as an unstated step). Per-glyph rows: the four commonest line-first openings.
8. One-sided Fisher, exact, alternative line-first share greater.
9. "Ordinary words" = share of all mid-line words (every opening glyph) whose drop is a word.

## Tolerances (all exact, no draws)
| Value | Printed digits | Match rule |
|---|---|---|
| line-first n, mid-line n | integer | equal |
| shares | 0.1 percent point (e.g. 84.8%) | equal after rounding to 1 decimal; also checked against the full floats logged under the table (1e-12) |
| ordinary share | 0.1 percent point | same |
| Fisher p | 2 significant digits (5.4e-11, 7.5e-31, .046, .16, .57 ...) | equal after rounding to the printed digits; also against the full logged floats at relative 1e-9 |
| calls | pass/fail | follow from matched numbers: A and B pass the pooled rule (p < 0.01, within 10 points of ordinary); per-glyph B rows show no gap (d, q, y, s within 1 point); A o, y, q p < .05 |

## Deciding rows
Voynich A, A opening o/d/y/q, Voynich B, B opening d/q/y/s: n, share, mid n, mid share, ordinary
share, p. The Latin row is out of scope. F158's rounded per-glyph numbers (B d 92.7/92.7 ...) are
checked against the same rows. The "mix effect" reading is a call; it follows if the per-glyph B
gaps are within 1 point and the A per-glyph gaps are smaller than the pooled gap.

## Loader rule
If the logged values reproduce only with letters inside `{...}` deleted (pre-T796 loader), that
reading is the judged one and the committed loader's values are reported beside it.

## Solver
Not used. `git log -1 --format=%h -- solver` = 6241009.
