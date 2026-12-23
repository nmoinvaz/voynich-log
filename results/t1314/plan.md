# T1314: recount of T225 (core-pair information), plan

Written before any count. Read so far for T225: its tasks.csv row, results/t225.md and F223.
No T225 script or log has been opened, and I do not remember T225's code.

The issue names surface-laptop-4 and Python 3.10. The coordinator assigned this Mac mini and
`python3.14 -I -B`, one process at nice 10.

Data: ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt,
sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc.

## Primary parse (guesses where the three sources are silent)

1. Section: the page header's `$L=A` or `$L=B`. Pages without `$L` are left out.
2. Loci: paragraph text only (locus type `P*`). Each locus line is one line.
3. Markup: drop `<!...>` comments, `<%>`, `<$>`, `<~>` and `{}` braces. `[x:y]` reads as `x`.
   `<->` splits words.
4. Words: split on `.` and `,`.
5. A word holding anything but a-z (`?`, `@NNN;`, `'`) is unreadable. It forms no pair, and its
   neighbors are not joined across it.
6. Glyphs: `cth ckh cph cfh ch sh` are one glyph each; every other letter is one glyph.
7. Pairs: adjacent words of one line.
8. Near copy: the two full words differ by an edit distance of 0 or 1 in glyphs. Such pairs are
   removed once, before any cell, so every cell has the same pairs.
9. Core: the glyphs left after dropping `a` from the start and `b` from the end. All empty cores
   are one class.
10. MI: plug-in mutual information of (first core, second core), in bits.
11. Null: permute the second words among all pairs of the section. All nine cells use the same
    permutations. Excess = MI - mean null MI.
12. Draws: 1,000 permutations, `random.Random(1314)` for A and for B.

One-at-a-time variants (200 permutations each) are printed beside the primary run: all loci;
`,` joins words; raw EVA letters; near copy as identical only; near copy at distance 2 or less;
unreadable words kept as they are; unreadable words dropped and the gap closed; `<->` joins;
words shuffled within each page, then pairs rebuilt; words shuffled within each line.

## Deciding rows

| Row | T225 value | Kind |
|---|---:|---|
| Pairs A | 9,034 | exact |
| Pairs B | 19,539 | exact |
| B a0b0 | +0.186 | draw-based |
| B a1b0 | +0.235 | draw-based |
| B a1b1 | +0.239 | draw-based |
| B a0b1 | +0.208 | draw-based |
| A a0b0 | +0.079 | draw-based |
| A a1b1 | +0.141 | draw-based |
| A a2b1 | +0.142 | draw-based |
| A a1b0 | +0.118 | draw-based |
| Best cell B | a1b1 | argmax of excess |
| Best cell A | a2b1 or a1b1 | argmax; F223 states the two are tied |

The other ten A and B cells in the report's table are compared and listed, but do not decide.
F223's model 4, Latin and Timm numbers are out of scope by the issue and are listed as such.
F223's caveat "B's a1b0 is within 0.004 of the best" is compared and does not decide.

## Tolerance for draw-based values

`3 * sd * sqrt(1/n_t225 + 1/n_mine) + 0.0005`

`sd` is the standard deviation of that cell's null MI over my draws. `n_mine` is 1,000. `n_t225`
is T225's draw count, which the three sources do not state; it is filled in from the code after my
counts are pushed, and nothing else in the formula changes. 0.0005 is the report's rounding.

## Verdict

Judged under the reviewed code's convention for every step the report and task row leave open,
with 1,000 of my own draws. supported: every deciding row matches. refuted: a deciding row fails,
with the case given. undecided: a check cannot run.
