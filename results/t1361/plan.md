# T1361: independent recount of T365 (issue #964)

Written before any count. Read so far: issue #964, results/t365.md, the T365 row of tasks.csv, the F373
row of findings.csv, and the closing comments of #425 and #388 (lines naming T365/F373 only).
scripts/t365_paragraph_formulas.py, its imports and scripts/t363_cribs.py have not been read.

Run facts: origin/main at 9e30a39e; solver/ last changed at 73d38a1c (main checkout built, up to date;
this task does not use it). Python 3.10.0, standard library, one process, below-normal priority.
Input: dl/ivtff/ZL3b-n.txt, sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc.

## Deciding rows (all must match, to the last printed digit)

Sections are (Currier $L, $I) with 30 or more paragraphs.

| Row | Paragraphs | First: top, share, top 3 | Last: top, share, top 3 | Other: first / last |
|---|---:|---|---|---|
| A H | 179 | tchor 2%, 7% | daiin 12%, 17% | daiin 4% / daiin 7% |
| A P | 44 | pcheol 5%, 9% | daiin 7%, 11% | daiin 7% / dy 4% |
| B B | 89 | pol 4%, 9% | shedy 6%, 12% | sol 4% / oly 4% |
| B H | 66 | pchedar 5%, 11% | chey 5%, 11% | daiin 5% / okam 3% |
| B S | 285 | tchedy 2%, 6% | chedy 2%, 6% | daiin 6% / am 3% |

- D1: exactly these five sections reach 30 paragraphs.
- D2-D6: one row above each: the count, the eight words and shares.
- D7: ten calls: AH end undecided, the other nine refuted.
- Call rule, in integers: consistent if 100*top >= 25*n; refuted if 10*top < n and 5*top3 < n; else undecided.

## Verdict

supported if D1-D7 all match under the reading below; refuted if one fails under it, with a concrete
case; undecided if a check cannot run. A percent is round-half-even of 100*count/n, computed exactly.

## Blind reading (fixed now; the reviewed code's convention replaces it where the report is silent)

- Page header gives $L and $I. Lines are the P-type loci of a page, in file order.
- A paragraph starts at a line holding <%> and ends at a line holding <$>.
- Words: inline <!...> comments, <%> and <$> removed; <->, <~>, '.' and ',' split words;
  [a:b] takes a; braces dropped, letters kept; a word with anything outside a-z is not a word.
- A line's first (last) word is its first (last) readable word; a line with none is skipped.
- Other first words: lines that do not start a paragraph. Other last words: lines that do not end one.
- A tie for top word goes to the word seen first; ties are listed.

## Checks

1. Blind pass: count, commit and push before reading the reviewed code.
2. Read the code, adopt its unstated conventions, list each with its effect, and judge under them.
3. checks.csv: each deciding value, reported and recounted; failing cases as file:line.
4. A negative control: the comparison must fail on a changed reported value.
5. Two runs byte-identical.
