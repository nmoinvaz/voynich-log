# T806 plan

Committed before the gate, the placebo and the score. No real touching pair has been compared. The rule is the filed one (issue #409, tasks.csv), with Random(806) and the amendments below.

## Inputs

| Text | File | sha256 |
|---|---|---|
| ZL | ZL3b-n.txt | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| IT2a | IT2a-n.txt | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |

## Amendments, approved before scoring

Parts of the filed rule could not work. This was measured on words already exchanged within their cells, so real neighbor order was not read.

- A1. Residual: length less the page mean, then less the mean at the same word position in the line. Positions are pooled over the file and redone in every draw.
- A2. A D call, and "supported", need p <= .05 and D >= E1/2.
- A3. L: the mean product of residuals over touching pairs where both words are longer than the page median, less its null mean, over the residual variance.

| Arm | Filed rule | With A1 to A3 | Bar |
|---|---|---|---|
| drift, D calls, ZL / IT2a | 16 and 14 of 60 | 0 and 1 of 100 | at most 10% |
| shortening, D calls | 8 and 3 of 60 | 4 and 11 of 100 | at most 10% |
| split, L calls | 18 and 20 of 20 | 5 and 10 of 200 | at most 10% |
| nothing, D calls | 5 and 2 of 60 | 5 and 11 of 100 | at most 10% |
| match .035, D calls | 55 and 55 of 60 | 189 and 188 of 200 | at least 80% |
| match .07, L calls | 60 and 60 of 60 | 179 and 190 of 200 | at least 75% |

- Drift: D keeps about .14 of a tie that fades over 10 words.
- Shortening: short lines lose pairs at longer lags near their ends.
- Split: an excess over two classes is symmetric, so short pieces pairing reads as long words pairing.

If the nothing or shortening arm exceeds 20 of 200 in the formal gate, the call is untestable, with no further tuning.

Split words alone give E1 .064 to .075 at 6%, near F076's +.082, and pass D. L is the only guard against them.

## Choices the filed rule leaves open

Sent to the coordinator before this commit and approved as written.

1. Lines: every P locus of $L=B pages, A beside. A comma is a space. The first of alternative readings is used. Braces and apostrophes are dropped. `@nnn;`, ch, sh and benched gallows are one unit each. `<~>` is a drawing gap.
2. A line is a locus. Positions count every written word. Eligible words run from the 3rd to the second-last, not beside a gap, with no `?`. An unread word keeps its place, so its neighbors never touch.
3. Page mean and median are over eligible words. E_k is divided by their mean squared residual.
4. The first-glyph class is the word's first unit.
5. p = (1 + null values at or above the observed) / 1000.
6. Each gate run takes a fresh exchange. The matching, drift (AR1 with a 10-word time) and per-line plants rank each cell's lengths onto a latent score, with the weight tuned to the target E1. Shortening adds F771's B slope (ZL .045, IT2a .010 glyphs per word). Split cuts 6% of the words with 2 or more units at a random point.
7. Placebo: the line two further down among the page's B paragraph lines, both words eligible, the same null.

## Fixture

The loader is checked on drawing gaps, unread words and markup. The statistic matches a word-by-word rewrite to 1e-9. A made-up text with a known lag-1 tie (E1 .50) is called, and one without it is not.

## Order

1. Commit this plan and the script.
2. Run the gate and the placebo, then commit both.
3. Score only if the gate passes and the placebo is testable.
