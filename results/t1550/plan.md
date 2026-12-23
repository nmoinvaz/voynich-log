# T1550 plan: independent recount of T145

Written before any count. Issue #1153.

## Sources read before this plan

- results/t093_094_145_146_148.md, results/t127_129_092.md, results/t142_143.md,
  results/t138_141.md (T139 section, T127's measure on controls).
- Rows T145, T143, T127 and finding F155. Also the rows T126, T139, T785, T796, T1403 and findings
  F124, F140, F141, F882, F1489, and three command lines of results/t1403/README.md, shown by one
  search.
- The first docstring lines of scripts/t093_094_145_146_148.py and scripts/t127_129_092.py.

## Independence breach

A command meant to stop at a script's closing quotes did not stop on a one-line docstring. It
printed the whole of scripts/t142_143.py (a t143 script) before this plan. It showed: a within-page
shuffle by sampling each page's lines, 200 draws, seed 8, a filter of pages with at least 4 lines,
and calls to a shared loader (not opened). No chant code is in that file. The blind pass below uses
neither the 4-line filter nor the seed. It is not fully blind for T127's measure.

## Counts

Cantus (dl/cantus/csv/chant.csv):

1. Every row with a non-empty volpiano field, in file order. No deduplication.
2. Staff lines: split the melody at each run of the digit 7.
3. Notes: 8 9 a-h j-s, upper case (liquescent) read as the same note, ) and ( read as 8 and 9.
   All other characters are ignored. A line's first note is its first such character.
4. Lines without a note are dropped. A chant counts if at least 2 lines remain.
5. Real share: adjacent line pairs within a chant with the same first note, over all adjacent pairs.
6. Baseline: 200 shuffles of each chant's lines, seed 1550. Shuffled = mean share over the draws.
   Ratio = real / shuffled. p = (1 + draws with share <= real) / 201.

Voynich A and B (dl/ivtff/ZL3b-n.txt):

1. Paragraph loci (type P), grouped by page; language from the page variable $L.
2. Drop <...> markup and {...} brace marks but keep their letters; [a:b] takes a; @ddd; is one
   glyph; words split at . and , and at drawing gaps.
3. First glyph of a line: the first glyph of its first word, with ch, sh, cth, ckh, cph, cfh as one
   glyph each.
4. Pages with at least 2 lines. Same pairs, shuffles (within page), share, ratio and p as above.
5. Also reported: the loader that deletes letters inside {...}.

Beside, not deciding: the exact expectation, sum over units of sum_g c_g (c_g - 1) / n over pairs.

## Tolerances

| Value | Rule |
|---|---|
| Unit counts (chants, pages) | exact |
| Real shares (1 decimal of a percent) | exact to the printed digit |
| Shuffled shares, ratios, p | within 4 sqrt(SE_target^2 + SE_own^2) + half the last printed digit |

- SE_own of a shuffled share: SD of the per-draw share / sqrt(own draws). SE_target: the same SD /
  sqrt(target draws). Target draws are 200 (T145 row), replaced by the count the code ran once read.
- SE of a ratio: ratio x SE_share / shuffled.
- SE of p: sqrt(p (1 - p) / n). Where p is at 0, 1 or the floor 1/(n+1) in either run, both SE use
  the pooled value pbar = (hits_target + hits_own + 1) / (n_target + n_own + 2), where hits is the
  number of draws with share <= real.
- Values printed in the report's tuple line are draw-based (ratio, p) or exact (chant count) and are
  judged the same way, at their printed precision.

## Deciding rows

All values of the T145 table (chants or pages, real, shuffled, ratio, p for Cantus, A and B), the
tuple line, F155's numbers, and the call: Voynich-like if the Cantus ratio is <= 0.7 with p < 0.01,
not if >= 0.9. The finding also needs A and B below the chant ratio (their ratios are deciding
values themselves).

## Decision

- supported: every deciding value matches and the call follows.
- refuted: a deciding value fails, shown with a concrete case.
- undecided: a check cannot run.

After the blind pass is pushed, the code is read. Unstated steps take its convention and are listed
in unstated.csv. If the logged values reproduce only under the loader as it ran when logged, they
are judged under it, with the committed loader's values beside them. A value that depends on set
order is run at hash seeds 0 to 4 and judged by the spread.
