# T1307 plan: recount of T358 (issue #910)

Written before any count. Read so far: issue #910, the T358 row of tasks.csv, F354, `results/t358_ZL3b-n.md`, `results/t358_IT2a-n.md`, and the head and locus codes of the two IVTFF files.

## What is counted

For ZL3b and IT2a, sections A+B, A and B: the number n of pairs at d = 0, O/E of a shared first glyph at d = -2..+2, z at d = 0, and the peak O/E(0) - (O/E(-2) + O/E(+2)) / 2.

The Bible and T331 comparison texts are out of scope. They are not rebuilt, so the control half of T358's rule is not checked here.

## Parse

1. Files `dl/ivtff/ZL3b-n.txt` and `IT2a-n.txt`. Section is the page header's `$L` (A or B). Other pages are dropped.
2. Loci of any P type. A paragraph starts at `<%>` and ends after `<$>`, and never crosses a page.
3. A line containing `<->` or `<~>` has a gap. A pair needs two consecutive lines of one paragraph, both without a gap.
4. Remove `<...>` tags and comments and apostrophes. `[a:b]` takes `a`. Braces are dropped and their content kept. `@nnn;` is one sign.
5. Words split on `.` and `,`. Empty words are dropped.
6. The first glyph is `cth`, `ckh`, `cph`, `cfh`, `ch`, `sh`, otherwise the first character, lower-cased. A pair with `?` as either first glyph is dropped.
7. A word's place is its start offset in EVA characters, with one for each space between words.
8. The word above a lower word is the last upper word starting at or before that offset. There is none if the offset is at or past the upper line's length.
9. The lower word is not the first of its line. The compared word is d words from the word above. It is dropped if outside the upper line.

## Null

1000 permutations of first glyphs among the words of the no-gap paragraph lines, within cells of (page, fifth of the line, class). The fifth is floor(5 * start / line length). The class is first, last or middle word of the line. E is the mean count over permutations, and z = (O - E) / sd. Seed 1307.

A permutation cannot pair a word with itself. How T357 handles "no self-matches" is to be read after the first pass.

## Tolerances

- n matches exactly.
- A draw-based value matches if |recount - printed| <= 3 SE + half a unit of the last printed digit. The half unit covers the rounding of the printed value.
- SE is the Monte Carlo standard error at 1000 permutations, from my own draws:
  - O/E: (O/E) * (sd / E) / sqrt(1000).
  - Peak: delta method on the three counts per permutation, sd of the linear term / sqrt(1000).
  - z: sqrt((1 + z^2 / 2) / 1000).

## Deciding rows

All Voynich rows (A+B, A, B) of both reports: n, the five O/E, z and peak. F354's printed manuscript values are deciding too. Control rows are listed as out of scope and do not decide.

## Decision rule

From the issue. Supported if every deciding value matches. Refuted if one fails under the reviewed code's convention, with a concrete case. Undecided if a check cannot run.

Unstated steps are first run with the readings above. After the first pass is pushed, T358's and T357's code is read, each difference goes to `unstated.csv` with its effect, and the values are judged under the code's convention. Tolerances stay as written here.
