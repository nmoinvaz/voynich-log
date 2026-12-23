# T1324 plan: recount of T355 (vertical first-glyph repeat, position held)

Fixed before any count. Sources read: results/t355_ZL3b-n.md, results/t355_IT2a-n.md, T355's row in
tasks.csv, F351 in findings.csv, issue #927. No T355 script or log was opened.

What I carry over from an earlier task: a memory note from the T348 recount (#913) says scripts built
on `t328_gap_junction.lines` keep only `$L=A/B` pages and drop words with a character outside a-z.
I have seen no T355 code. The first pass below does not use the note.

## First pass (my own reading)

Data: dl/ivtff/ZL3b-n.txt and IT2a-n.txt, sha256 recorded in the output.

1. Lines: every paragraph locus (type `P`) on every page, in file order.
2. Text: drop `<!...>` comments and `<@...>` tags, take the first reading of `[a:b]`, drop `{}`,
   read `@nnn;` as one unreadable character. `<%>` opens a paragraph and `<$>` closes it.
3. A line with `<->` or `<~>` is a gap line.
4. Words: split on `.` and `,`, lowercased.
5. Line pairs: upper and lower are adjacent paragraph loci of one page and one paragraph, and neither
   is a gap line.
6. Place: EVA characters from the line start, one per word break.
7. The word straight above a lower word is the upper word with the last start at or before the lower
   word's start. No pair if the lower word starts at or past the upper line's end.
8. Pair at offset d: lower word index >= 1; upper word index is the one straight above plus d, and it
   exists. Both words must be all a-z.
9. First glyph: first EVA letter. Whole word: the string.
10. Null: for each d, shuffle the lower words among that d's pairs within (page, fifth of the line),
    fifth = floor(5 i / words in the lower line). 1000 permutations, seed 1324.
11. O/E = observed matches / null mean. z = (observed - null mean) / null sd (n - 1 divisor).
12. Halves: pages with pairs, in file order, shuffled by `random.Random(355)`; first half is half 1.
13. Also printed, not scored in the first pass: the draw-free mean and variance of the same null
    (Hoeffding's permutation formulas).

## Judged pass

After the first-pass counts are pushed I read T355's code. Every step where it differs from the list
above goes in unstated.csv with its effect, and the verdict is judged under the code's convention.

## Tolerances

- Exact counts (n): equal.
- Draw-based values (O/E, z): |own - printed| <= 4 sqrt(SE_t^2 + SE_o^2) + half the last printed
  digit. SE_o(O/E) = O/E * sd / (mean * sqrt(N)). SE_o(z) = sqrt((1 + z^2 / 2) / N).
  SE_t = SE_o sqrt(N / 1000). N = 1000, so SE_t = SE_o.
- The coordinator's message asks for 3 own Monte Carlo standard errors. The issue's rule above was
  fixed first and differs. The issue's rule decides. checks.csv also reports
  |own - printed| <= 3 SE_o + half the last digit, and any disagreement is named in the README.

## Deciding rows

- n for d = -2..+2 in ZL3b and IT2a (10).
- ZL: first-glyph O/E at d = -2, 0, +2; z at d = 0; the two half z at d = 0; whole-word O/E at
  d = -2..+2; whole-word z at d = 0.
- IT2a: first-glyph O/E and z at d = 0; half 1 z at d = 0; whole-word O/E and z at d = 0.
- The calls: T355's rule applied to my values gives refuted for ZL and undecided for IT2a.

Every other cell of the two tables is checked and reported but does not decide. F351's "T348 excess
(O/E 1.11)" is T348's number and is not recounted.

ZL's call turns on a half z printed as 2.0 against a bar of 2. If my drawn values give another call,
and the value that flips it matches within tolerance, the draw-free z decides the call.

## Verdict

supported if every deciding row matches and both calls follow. refuted if a deciding row fails under
the judged pass, with a concrete case. undecided if a check cannot run.

## Runner

The issue names surface-laptop-4 and Python 3.10. The coordinator assigned this to the Mac mini with
python3.14 -I -B, standard library only, one process at nice 10.
