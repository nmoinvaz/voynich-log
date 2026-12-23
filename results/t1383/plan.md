# T1383 plan: recount of T178 (F180) and T181 (F183)

Written before any count. Solver commit on origin/main: 73d38a1c (not used here).

## Sources read so far

- Issue #986.
- The T178 and T181 sections of `results/t177_183.md`.
- The task rows of T178 and T181, and findings F180 and F183.
- The names of the `dl` folders, the head of `ZL3b-n.txt`, `Latin.xml` and `dante.txt`, and a count of
  ZL3b locus types, inline tags and characters.

`t177_183.py`, its imports and its logs are not read until the counts are pushed.

## A conflict in the issue text

Issue #986 says T181 compares *word* distributions. The report table ("JS of glyph (letter) pairs"),
the T181 task row ("JS divergence of glyph-pair distributions") and F183 ("glyph pairs") all say glyph
pairs. The issue rule says "as the tasks cut them", so glyph pairs decide. Word JS is printed beside
them for information only.

## Run

Python 3.14 standard library, `python3.14 -I -B`, one process at `nice -n 10`. Scripts
`scripts/t1383_*`. Outputs in `results/t1383/`, run twice and compared with `cmp`.

## Blind pass parse (my choices where the report and task rows say nothing)

1. ZL3b (`dl/ivtff/ZL3b-n.txt`): keep loci whose type starts with `P`. The page language is `$L` in
   the page header.
2. Paragraph: opens at `<%>`, closes at `<$>`. A page change also closes it. A `P` line outside any
   paragraph opens one.
3. Cleaning: `<->` and `<~>` separate words. Other `<...>` items are removed. `[a:b]` takes `a`.
   Braces go and their letters stay. `@NNN;` codes, apostrophes and `?` are removed. `.` and `,`
   separate words.
4. Glyph: one EVA letter a-z.
5. T178 ratio: over paragraphs of 3 lines or more, the mean glyphs of all final lines over the mean
   glyphs of all other lines. A and B separately.
6. Latin control: `dl/bible/Latin.xml` chapters in file order, lower case, letters only. Each line is
   filled greedily with whole words up to a width drawn from the A and B non-final line glyph counts.
   A line always takes at least one word. The first 300 chapters that give 3 lines or more. The
   widths are random, so 200 seeded draws; report the mean and sd.
7. Dante control: `dl/verse/dante.txt` between the Gutenberg markers. Blank lines separate
   paragraphs. Stanzas of 3 lines or more. Glyphs are letters.
8. T181 samples: paragraph words of A pages and of B pages in file order. n is the smaller of the two
   word counts. Latin and Italian (`dl/bible/Italian.xml`) give their first n words.
9. Halves: the first n // 2 words against the next n // 2.
10. Distribution: adjacent letter pairs inside words, no boundary mark. JS in bits.

The reviewed code may differ on any of these. After the blind counts are pushed, each difference goes
into `unstated.csv` with its effect, and the verdict is judged under the reviewed code's convention.
If its loader at task time differs from the committed one (for example braces deleted), judge under
the task-time loader and report the committed loader's values beside it.

## Tolerances (issue rule)

- Exact counts, means, ratios and JS values match to their last printed digit.
- A draw-based value matches within `4 * sqrt(SE_target^2 + SE_own^2)` plus half its last printed
  digit. Where the target reports no SE, `SE_target = SE_own * sqrt(own draws / target draws)`. Here
  one target draw has the sd of one draw as its SE.
- A p or share at 0, 1 or the floor `1/(draws+1)` takes both SEs from the pooled value,
  `sqrt(pbar(1-pbar)/n)`, `pbar = (hits_target + hits_own + 1)/(n_target + n_own + 2)`. None of the
  compared values is a p or share.
- Whether a value is draw-based follows the reviewed code.

## Deciding rows

| Row | Target | Printed digits |
|---|---:|---:|
| T178 Latin wrapped, paragraphs | 300 | 0 |
| T178 Latin wrapped, ratio | 0.73 | 2 |
| T178 Dante, paragraphs | 4753 | 0 |
| T178 Dante, ratio | 1.00 | 2 |
| T178 A, paragraphs | 232 | 0 |
| T178 A, ratio | 0.66 | 2 |
| T178 B, paragraphs | 417 | 0 |
| T178 B, ratio | 0.63 | 2 |
| T181 JS A vs B | 0.0942 | 4 |
| T181 JS A halves | 0.0054 | 4 |
| T181 JS B halves | 0.0049 | 4 |
| T181 JS Latin vs Italian | 0.1788 | 4 |
| T181 JS Latin halves | 0.0161 | 4 |

Calls:

- T178: A and B ratios are 0.75 or less, with the Latin control at 0.75 or less and Dante at 0.9 or
  more.
- T181: JS(A,B) is at least half of JS(Latin, Italian).

`checks.csv` also lists the three-decimal forms in the issue (.094, .179, .016) and the findings' key
numbers.

## Decision

- supported: every deciding value matches and both calls follow.
- refuted: a deciding value fails under the reviewed convention, with a concrete case.
- undecided: a check cannot run.
