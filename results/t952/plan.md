# T952 · Does an independent recount reproduce T934's line phase?

[Issue 555](https://github.com/nmoinvaz/voynich-log/issues/555), branch runs/i555-t952 from origin/main (6088e514).
Runner surface-laptop-4, Python 3.10 standard library, one process at below-normal priority.
Frozen before any count. Inputs read: the issue body, the rule on #537, results/t934/README.md
and results/t784/plan.md. T934's and T784's code and tables are not opened until the recount is written
and run; after that they are read only to name differences.

## Rule (issue body)

Rebuild T784's page and paragraph selection, the per-page first and last paragraph lengths, the count X of
interior starts after an even preceding line total, and the exact null by dynamic programming over
within-page exchanges of interior lengths. Compare pages, starts, X, E, the upper p, the critical X, the
exact size and the power under a (3/2)^X tilt. supported if every decisive number reproduces (counts exact,
probabilities to 4 decimals); refuted if a decisive number fails under the stated reading, with a concrete
case; undecided if a check cannot run.

Decisive numbers (from T934's README and the #537 table), both readings:

| Reading | Pages | Variable | Starts | X | E | Upper p | Critical X | Size | Power |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL3b-n | 48 | 40 | 264 | 135 | 134.57 | .5038 | 148 | .042948 | .895780 |
| IT2a-n | 56 | 43 | 281 | 146 | 144.04 | .4267 | 158 | .042112 | .908494 |

Beside, not decisive: quire 20 and the rest apart (ZL 22 pages 206 starts X 102 E 103.61 p .6200; 26 pages
58 starts X 33 E 30.97 p .3186; IT 22 pages 210 starts X 107 E 106.14 p .4797; 34 pages 71 starts X 39
E 37.90 p .4372), the shared-page statements in the README (all 48 ZL pages qualify in IT2a; paragraph
counts differ on 18 shared pages; 8 pages qualify only in IT2a), the margins SHA256 and the sampled
null and plant calls (9 and 185 ZL, 7 and 181 IT).

## Method

1. Read ZL3b-n.txt and IT2a-n.txt from the data folder. Page header gives `$H`, `$L`, `$Q`. A page needs
   a numeric folio (fRos out), H in 1 to 5, L A or B, at least 4 paragraphs. Quire 20 (`$Q=T`) stays in.
2. A line is a P locus line. A paragraph runs from a line starting `<%>` to the line holding `<$>`, or to
   the next start or the page end. Only lines inside paragraphs are numbered; the first is line one.
3. For a page with n paragraphs, lengths l1..ln. Starts 3 to n-1 are counted (interior prefix: l1 plus the
   first j interior lengths, j = 1 to n-3). X counts those after an even total. Observed X is counted twice:
   from prefix sums and from explicit line numbers.
4. Null: the m = n-2 interior lengths are permuted within the page; l1 and ln are fixed. Every ordering of
   parities is equally likely (C(m, odd) orderings). Page law by dynamic programming over positions and odd
   count, in integers. Second law by gap compositions: the even interior lengths are spread over the odd+1
   gaps between and around the odd ones, and X is read from the gap sizes. Pages convolve in integers.
5. Exact upper p = integer tail over total as a Fraction; E as a Fraction. Critical X is the smallest X with
   tail at most 1/20, size the tail there. Power: weights count(x)·3^x·2^(Xmax−x), tail at the critical X
   against 4/5. Comparisons use Fractions; tables print 6 decimals.
6. Toy checks: exhaustive permutations of small length lists with ties, all-even interiors and both first
   parities against both page laws; an indexing mutation that counts the last start must differ from the
   exhaustive count.
7. Margins hash: SHA256 of the UTF-8 repr of the sorted list of (page, l1 mod 2, m, odd interior count)
   tuples, compared with the two hashes on #537 (536b0e91… ZL, 7148c434… IT).
8. Sampled calls: Random(934) once, ZL then IT, null then plant, 200 draws per arm by randrange over the
   integer weights in ascending X order; a draw is a call when X is at least the critical X.
9. Two runs byte-identical (no randomness beyond item 8, which is seeded).

## Unstated steps (taken from the plan text, to be listed with their effect)

| Step | Default taken |
|---|---|
| Page of a line | the last page header read |
| Locus suffix lines | skipped (only the first reading of a line counts) |
| Comment `<!...>` before `<%>` | removed before testing for a start |
| Numeric folio | `f` digits then r or v, optional digit |
| Ending without `<$>` | next start or page end closes the paragraph |
| Line outside a paragraph | not numbered |
| Margins hash input | list of tuples over all qualifying pages |
| Sample call rule | X at least the critical X |

Each is swept in results/t952/unstated.csv. Where a default fails a number, the failure is listed with the
page and file:line, then the sweep tells which reading, if any, reproduces T934's numbers. A reading found
only by fitting to T934's numbers is labeled fitted, not independent.

## Outputs

scripts/t952_recount.py, scripts/t952_unstated.sh, results/t952/{plan.md, pages.csv, score.csv, checks.csv,
unstated.csv, README.md}.
