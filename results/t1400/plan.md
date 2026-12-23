# T1400 plan: independent recount of T190 and T195 (issue #1003)

Written and pushed before any count. Read so far: issue #1003; the T190 and T195 sections of
results/t184_192.md and results/t193_200.md; their task rows; F192 and F197; the structure of
artifact/data.json and the text of artifact/index.html; the ZL3b line format. Not opened:
t184_192.py, t193_200.py, anomaly_map.py or any other import of theirs.

## Inputs

- Scores: artifact/data.json (blob 2d05e766, one commit, ad89c981), field 6 of each word token.
  The T190 row says "anomaly map data" and gives no path. This is the only anomaly-map data file
  in the tree (artifact/index.html fetches it), so it is read as the file named. No stop.
- Text: ZL3b-n.txt (sha256 bf5b6d4a...), from ../../voynich-log/dl/ivtff.
- Python 3.10.0, standard library, one process, below-normal priority. Solver (73d38a1c) unused.

## Blind reading (fixed now)

1. Odd: over all word tokens in data.json, both languages together, k = floor(0.05 N); cut = the
   k-th largest score; a token is odd if its score >= cut.
2. Lines: ZL3b P-type loci, on every page. A paragraph's first line is one holding `<%>`; every
   other P line is an "other" line.
3. Words: split on `.`, `,` and `<->`; drop `<...>` tags; `[a:b]` takes a; braces removed and
   their letters kept; only words made of a-z are kept.
4. Score of a ZL3b word: the data.json value for (page language, word). A word with no value is
   dropped and counted.
5. The first kept word of every line, first or other, is excluded.
6. Share = odd words / words, pooled over the first lines.
7. Null: 500 draws; within each page, shuffle the first/other labels over its P lines
   (random.Random(1400), pages in file order). "Random line" = mean share over draws.
   p = (1 + draws with share >= observed) / 501, compared in integers.
8. Paragraphs = number of first lines.
9. p and f: words holding p or f are dropped after step 5, from numerator and denominator;
   the odd marks are not recomputed.

Beside it, not deciding: data.json's own lines (first line = first word has class P), variants of
steps 1, 2, 5 and 9, a second seed and a 10,000-draw run.

After the blind counts are pushed, the reviewed code is read. Each step the report or task row
leaves unstated then takes its convention, listed in an unstated-steps table, and the numbers are
judged under it. The blind numbers stay in the README. If only the loader as it ran on 2026-12-18
reproduces the logged values, that loader is judged and the committed one reported beside it.

## Tolerances and deciding rows

n_t = draws the reviewed code ran (500 until read), n_o = 500. SE = own binomial SE for p; for a
shuffled share, SE_own = sd of the 500 draw shares / sqrt(500) and SE_target = SE_own *
sqrt(n_o / n_t). tol = 4 * sqrt(SE_target^2 + SE_own^2) + half the last printed digit.
If a p in either run is 0, 1 or at the floor 1/(n+1), both SEs are sqrt(pbar(1-pbar)/n) with
pbar = (hits_t + hits_o + 1) / (n_t + n_o + 2).

| Row | Quantity | Target | Pass if |
|---|---|---:|---|
| D1 | paragraphs | 711 | exact |
| D2 | T190 odd share, first lines | 6.6% | rounds to 6.6% |
| D3 | T190 random line | 4.8% | within tol (half digit 0.05 points) |
| D4 | T190 p (hits_t = 0) | 0.002 | within tol; 0.0085 if hits_o = 0 and n_t = 500 |
| D5 | T190 call | p < 0.01 | own p < 0.01 |
| D6 | T195 odd share, first lines | 5.1% | rounds to 5.1% |
| D7 | T195 random line | 4.3% | within tol (half digit 0.05 points) |
| D8 | T195 p (hits_t = 1) | 0.004 | within tol (half digit 0.0005) |
| D9 | T195 call | p < 0.01 | own p < 0.01 |

All nine rows decide. supported if all pass; refuted if one fails under the judged reading, with a
concrete case; undecided if a check cannot run.
