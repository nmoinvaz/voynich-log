# T1355 plan: independent recount of T184 (hands 2 and 3, herbal B pages)

Written before any count. Python 3.10 standard library only. The reviewed script
`t184_192.py` and its imports are not read, imported or run until the counts file
`counts_frozen.csv` is written and its sha256 is recorded in `freeze.txt`. No git commit
is possible on this sprite (no credentials, commit nothing), so the freeze is the file
hash plus a timestamp.

Sources read for the rule: `results/t184_192.md` lines 1 to 6, the T184 row of
`tasks.csv`, row F186 of `findings.csv`. Nothing else about T184.

## Hypothesis

T184's values follow from its stated rule when recomputed from ZL3b by a runner who did
not write it: herbal pages in language B, 20 hand-2 pages and 6 hand-3 pages, word JS
divergence .478, null mean .425 over 200 random page splits of the same sizes, p .005.

## Stated rule (all the report gives)

- ZL3b pages with `$I=H` (herbal) and `$L=B`, grouped by `$H`.
- JS divergence of the word distributions of hand-2 pages vs hand-3 pages.
- Null: 200 random splits of the same sizes (20 and 6 of these 26 pages).
- "Differ if p < 0.01".

## Unstated steps (my choice before counting; each is varied in a grid, none is tuned)

| # | Step | Primary | Varied over |
|--:|---|---|---|
| 1 | Which lines | all text lines of the page, every locus type | paragraph loci only (`+ * =`) |
| 2 | Word split | `.` and `,` both split | `.` only (comma stays in word) |
| 3 | `[a:b]` | first alternative | second alternative |
| 4 | `{..}` | braces dropped, content kept | whole `{..}` group dropped |
| 5 | Words with `?` or `@nnn;` | kept as written | dropped |
| 6 | Inline `<..>` markup, `<%>`, `<$>`, `<->` gaps | removed | not varied |
| 7 | JS log base | bits (max 1) | natural log |
| 8 | JS weights | equal 1/2, 1/2 | token-count weighted |
| 9 | p | (1+k)/(N+1), upper tail JS >= observed | k/N; both print .005 at k = 0 or 1 |
| 10 | Seed | 1355 | T184 does not report one |
| 11 | Glyph units (cth ckh cph cfh ch sh), apostrophes | not applicable: JS is over whole words, no glyph unit enters | |
| 12 | Page unit | one `<fNN>` header block (f95r1 and f95r2 are separate pages) | |

Primary cell, chosen now: all loci, split on `.` and `,`, `[a:b]` first alternative,
`{}` content kept, `?` kept, bits, equal weights. After the freeze I read the reviewed
script and take its convention for each row, then judge the numbers under that cell. A
step the report leaves open is a plan defect, listed in README.md, not a failing check.

## Computation

1. Page table: counts of hand-2 and hand-3 herbal B pages.
2. Observed JS for every grid cell (frozen first).
3. Null for the selected cell, three ways: (a) 200 seeded draws, repeated 1000 times to
   show how often 200 draws sit at the floor; (b) 20000 seeded draws; (c) exact
   enumeration of all C(26,6) = 230230 splits, giving the exact null mean, SD and p.
   If (c) completes, no call depends on Monte Carlo draws.

## Tolerances (written before any count)

| Row | Target | Match rule |
|---|---|---|
| R1 hand-2 pages | 20 | exact |
| R2 hand-3 pages | 6 | exact |
| R3 JS | .478 | exact: round(own, 3) == 0.478 under the reviewed convention |
| R4 null mean | .425 | abs(own - .425) <= 4 * sqrt(SE_t^2 + SE_o^2) + 0.0005. SD = SD of null JS. SE_o = SD/sqrt(N_own) for a draw run, 0 for exact enumeration. SE_t = SE_o * sqrt(N_own/200) = SD/sqrt(200) |
| R5 p | .005 | target is at the floor 1/201 (or 1/200). Match if own 200-draw run (seed 1355) is at the floor and the exact p <= .01. Tolerance form too: abs(p_own - .005) <= 4 * sqrt(SE_t^2 + SE_o^2) + .0005, SE_t = sqrt(p(1-p)/200), p = exact p |
| R6 call | differ if p < .01 | follows if the exact p < .01 and the 200-draw p < .01 |

Deciding rows: R1 to R6 all decide. R3 is judged under the reviewed convention; R4 and
R5 under the same cell.

Verdict: supported if all deciding rows match and the call follows. Refuted if one fails
under the reviewed convention, with the concrete case (file:line in checks.csv).
Undecided if a check cannot run, for example if the reviewed convention cannot be read
off the script. A value that matches only under a non-reviewed cell is reported as a
convention sensitivity, not as a match.

## What would refute

- Page counts other than 20 and 6 from the ZL3b headers.
- Exact null mean outside tolerance, or exact p of .01 or more, under the reviewed cell.

## Controls

- JS self-check: JS(P,P) = 0, disjoint supports = 1 bit, symmetric.
- Split-null check: label permutation keeps group sizes 20 and 6.
- Run twice; outputs byte-identical.

## Amendment before any count

Row 1 variant "paragraph loci only" means locus code letter `P` (the letter after
the `@ * + = &` position mark, as in `@P0`, `+P0`, `=Pt`), not the position marks.
