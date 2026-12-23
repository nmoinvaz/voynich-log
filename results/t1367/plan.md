# T1367 plan: independent recount of T168 (#970)

Written before any count. `scripts/t162_169.py` and its imports are not yet opened.

## Read so far

- `results/t162_169.md`, T168 section (lines 73 to 79).
- The T168 row of `tasks.csv`, F170 in `findings.csv`, and the F1435 and F1437 rows.
- Also seen: line 88 of the report, the file's raw dictionary dump, from a text search. It prints T168's
  unrounded change and p (A .036029, .214893; B .078474, .000500). This recount therefore knows the
  targets beyond their printed digits, and B's p looks like a floor of 1/2001.

## Setup

- Data: `../../voynich-log/dl/ivtff/ZL3b-n.txt`, sha256
  `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`.
- Python 3.10 standard library, one process, below-normal priority. Solver commit 73d38a1c (not used).

## Blind first pass (the natural reading)

- Pages with `$L=A` or `$L=B`. Paragraph loci (type P). A paragraph runs from `<%>` to `<$>`.
- `<!...>` comments are removed. `<->`, `<~>`, `.`, `,` and spaces split words.
- `[a:b]` reads as `a`. Braces are removed and their letters kept. Apostrophes are removed.
- Only words made of `a-z` are kept. Unreadable words are dropped before line position is set.
- Glyphs: `cth ckh cph cfh ch sh` are one glyph each, every other letter is one.
- A candidate is a non-final line of a paragraph whose last word is one glyph.
- Glyphs before it: the glyphs of the line's other words.
- Comparison: the mean, over the other non-final lines of the same paragraph, of their glyphs without
  the last word. A candidate with no such line is left out.
- Change: mean of glyphs before / mean of comparisons - 1.
- p: sign flips of the per-line differences, two-sided, (hits + 1) / (draws + 1). 20,000 draws, seed 1367.
  Sums are compared as integers after scaling by the common denominator, so ties are exact.

The blind pass is committed and pushed before the reviewed code is read. Unstated steps then take the
code's convention. Each is listed in `unstated.csv` with its effect.

## Rows that decide the verdict

| Row | Target | Tolerance |
|---|---:|---|
| A lines | 63 | exact |
| A glyphs before it | 26.1 | ±0.05 |
| A other lines | 25.2 | ±0.05 |
| A change, % | +3.6 | ±0.05 |
| A p | .2149 | 4 SE of the difference + .00005 |
| B lines | 44 | exact |
| B glyphs before it | 46.5 | ±0.05 |
| B other lines | 43.1 | ±0.05 |
| B change, % | +7.8 | ±0.05 |
| B p | .0005 | 4 SE of the difference + .00005 |
| Call | refuted: neither filler nor squeeze | same call |

- SE of the difference is sqrt(SE_target^2 + SE_own^2). SE_own = sqrt(p(1-p)/20000).
- SE_target = SE_own * sqrt(20000 / target draws). The T168 section states no draw count, so it comes
  from the reviewed code.
- If either p is 0, 1 or 1/(draws+1), both SE use pbar = (hits_target + hits_own + 1) / (n_target + n_own + 2).
- Call: filler if change <= -10% and p < .01; squeeze if change >= +10%; otherwise refuted.
- If the logged values reproduce only under the loader of 2026-12-18, that loader is judged and the
  committed loader is reported beside it.

supported: every row matches. refuted: a row fails under that reading, with a concrete case.
undecided: a check cannot run.
