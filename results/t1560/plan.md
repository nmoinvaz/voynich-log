# T1560 plan: independent recount of T236

Written and pushed before any count.

## Sources read before this plan

results/t236.md, results/t234.md, the T234, T236 and T1560 rows of tasks.csv, F233 and F234 of
findings.csv, issue #1163. For data formats only: the header of dl/ivtff/ZL3b-n.txt, tallies of its
locus types, inline tags and page languages, dl/pliny/SOURCE.md and the header of Timm's text.
The repository README was searched for the Timm path, which printed its summary paragraph naming T236.

Not read or run: scripts/t236_intro.py, any t234 script, their imports, T236 logs.

## Two stages

The smooth window hybrid and the jump control need the T231 and T234 generator. None of the permitted
sources describes it well enough to rebuild it.

1. Stage 1 counts Voynich A and B, Timm and Pliny from the data files. It is committed and pushed
   before any reviewed code is read.
2. Stage 2 reads the code, lists what the plan left open, and rebuilds the two hybrid controls in
   this task's own script, without importing the reviewed ones.

## Stage 1 parse (my convention where the sources are silent)

Voynich (dl/ivtff/ZL3b-n.txt):

1. Page language from $L (A or B). Pages without it are dropped. Page order is file order.
2. Loci of generic type P only (P0, P1, Pb, Pc, Pr, Pt).
3. A line is a paragraph's first line if its text holds `<%>`.
4. Drop `<!...>` comments, `<%>`, `<$>` and `<@...>` tags. `<->` and `<~>` break words.
5. `[a:b]` reads as a. `.` and `,` both break words.
6. Braces, two loaders, both reported: keep (drop `{` and `}`, keep the letters) and delete (drop
   `{...}` with its letters).
7. `@NNN;` is one glyph. `'` is dropped.
8. A token holding `?` stays in the stream for position and neighbors but is not a type.

Types: forms with 3 or more uses in one language. Uses 1, 2 and 3 are taken in stream order.

Measures, per use:

- M1: 1 if the line is a paragraph's first line.
- M1b: 1 if the token is first on its line.
- M2: 1 if any of the previous 20 tokens on the same page is one edit away (one substitution,
  insertion or deletion of a glyph; identical does not count).
- M3: log of p(prev last glyph, first glyph) / (p(prev last) p(first)), over all adjacent pairs
  within a line of that text and layout. Undefined for the first token of a line.
- D: mean over first uses minus mean over 2nd and 3rd uses, pooled over types, skipping undefined
  values. M1, M1b and M2 in percentage points.
- p: 1,000 draws that pick which of each type's three uses counts as first. Two-sided,
  p = (1 + hits of |D*| >= |D| - 1e-12) / 1001. random.Random(1560).

Controls:

- Layout wrap: the control's tokens are poured from its start into the language's pages, paragraphs
  and lines, keeping each line's token count. It stops when either runs out.
- Timm: all lines of the text that do not start with `#`, split at whitespace.
- Pliny: books 20-27 of the Perseus XML, without note, bibl and head elements, lowercased, words are
  runs of letters.

## Gates and call

- A positive control "shows" its effect if D > 0, p < 0.01 and D beats the larger negative-control D
  by 2 points, in both A and B. The looser reading, D > 0 in both, is reported beside it.
- Jump control on M1, Timm on M2. Either failing gives control-failed and no Voynich scoring.
- A Voynich effect needs p < 0.01 and D beating the larger negative-control D by 2 points, in A and B.

## Tolerances

- Exact: type counts, token and line counts, and D of a text that involves no draw (Voynich, Pliny,
  Timm). D matches if it prints to the same last digit as T236's (within 0.05 points, 0.0005 for M3).
- p (1,000 draws each): |difference| <= 4 sqrt(SE_target^2 + SE_own^2) + half the last printed digit,
  SE = sqrt(p(1-p)/1000). Where either p is 1.000 or at the floor 1/1001, or 0, both SE come from the
  pooled value pbar = (hits_target + hits_own + 1)/(2002), sqrt(pbar(1-pbar)/1000).
- D of a generated text (the two hybrid controls): if my rebuild gives the reviewed seed's text, exact
  as above. Otherwise SE_target = SE_own = SD of D over 20 of my generator seeds, and the match is
  |difference| <= 4 sqrt(2) SD + half the last digit.
- A gate decided by one generated text is judged by the same spread, not as exact.
- Hash seeds: my script does not iterate sets. If the reviewed code's result depends on set order, it
  is reported over hash seeds 0 to 4 and judged by the spread.

## Rows that decide the verdict

Every number in F234: jump control M1 (A, B), Timm M2 (A, B), Voynich A M1, M2 and M2's p, Voynich B
M1, M1's p and M2, the B first-line negative controls (-2.3, -2.4), both gate outcomes and the call.

Reported, not deciding: the other cells of the results/t236.md table, including all M3 cells.

F234's exploratory sentence "no Voynich difference exceeds the negative controls by the 2-point bar"
is outside the hypothesis. It is checked signed (D - larger control D) and by size (|D| - larger
|control D|), and a failure is listed as a text slip.

## Verdict

- supported: every deciding value matches, and the gate outcomes and call follow.
- refuted: a deciding value or gate fails, with the concrete case.
- undecided: a check cannot run.

Loader: if T236's values reproduce only under one brace loader and the reviewed code used it, judge
under it and report the other beside it. Any step where stage 1 differs from the reviewed code is
listed in unstated.csv, and the numbers are judged under the code's convention.

## Run

python3.14 -I -B, standard library, one process, nice -n 10. Two runs, compared with cmp.
