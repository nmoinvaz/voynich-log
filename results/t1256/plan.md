# T1256: independent recount of T632 (#859)

Python 3.10 standard library, one process at below-normal priority. Script `scripts/t1256_recount.py`,
written before any count. Inputs: IT2a-n.txt and ZL3b-n.txt from `dl/ivtff` of the voynich-log checkout.
Solver standing rule: `git log -1 --format=%h -- solver` is 73d38a1c at origin/main f756895f; the solver is
not built, because this task uses no solver (same as T1122).

## Sources read before the first count

Only `results/t632/README.md`, `plan.md`, `t632.md`, F708 in `findings.csv`, the issue body, and the
STRUCTURE.md line that cites F708. I also read the comments of #241 (T632) and #609 (T1006) and the
plan of T1006 (which names T611's draw count, 2,000, and seed). I did not open or run any `t611`, `t626`
or `t632` script, and I did not open `results/t611` or `results/t626`. My memory notes from T1198 say the
reviewed reader joins words at `<~>`, skips pages outside `f<n>r/v`, and loses a `<%>` that sits on an
unreadable line; those notes are not from this task's plan and are used only as a labelled toggle below.

## What I rebuild

IT2a and ZL3b, Currier A and B separately, three initial glyphs y, t and ch, three line groups (all,
paragraph later, paragraph first). Per line with n readable words of which k begin with the glyph, the
chance that a shuffled line opens with it is k/n; expected count = sum of k/n (Fraction); variance = sum of
(k/n)(1-k/n); share = open count / words beginning with the glyph; null share = expected / the same
words; z = (observed - expected) / sqrt(variance); no z when the variance is 0. Fractions throughout.

## Primary parse (frozen before any count; each is a row of the unstated-steps table)

| # | Step | Primary reading |
|---|---|---|
| 1 | Pages | header `<fNNr|v[digit]>` only (`^f\d+[rv]\d?$`), `$L=A` or `$L=B` |
| 2 | Lines | loci whose type letter after the position marker is `P` |
| 3 | Comments | `<!...>` removed first |
| 4 | Paragraph start | page change, locus marker `@`, or `<%>` anywhere in the line |
| 5 | Paragraph start on a line with no readable word | the flag carries to the next retained line |
| 6 | `<$>`, `<%>` | removed from the word text; `<$>` ends nothing |
| 7 | `<->`, `<~>` | word breaks |
| 8 | Word separators | `.` and `,`; empty pieces dropped |
| 9 | `[a:b]` | first alternative |
| 10 | `{x}` | contents kept, braces dropped |
| 11 | `@NNN;` | one non-letter unit, kept and readable |
| 12 | Unreadable word | contains `?`; left out of the line (not in n, cannot open it) |
| 13 | Initial glyph | y: first letter y; t: first letter t; ch: first two letters ch |
| 14 | Word length | no filter |
| 15 | Line with no readable word | dropped |

## Checks and rules (exact unless it says draw-based)

1. Counts: for each of the 36 rows of `t632.md` "Opening shares" (both readings), open and total match
   exactly. Shares and null shares match when rounded half up to 3 decimals as percent, z when rounded to
   2 decimals (compared as z squared against exact bounds, no float). Gate: all 36 rows.
2. ZL analytic means (12 cells of "ZL null check"): equal when rounded to 5 decimals. Gate.
3. The 12 fixed comparisons: change = IT2a share / ZL share - 1 as an exact fraction, rounded to 2 decimals
   as percent; same direction (both shares on the same side of their null shares); pass = |change| <= 20%
   exact. Gate: all 12 match, and the verdict word (Replicated) recomputes.
4. F708 and README statements: 12 shares on ZL's side of expectation and within 8% of ZL's; later-line y
   IT2a A/B 37.1/42.8 against 15.4/12.0; z later-line y +15.6/+28.9, t +7.9/+15.0, ch -14.9/-17.1; y below
   expectation on first lines; first-line t 65/60. Each at the published rounding. Gate.
5. Enumeration: every line of up to 8 readable words in each reading is checked against all n! permutations
   of positions (`itertools.permutations(range(n))`, repeated values included); mean and variance of the
   opener indicator for y, t, ch equal the analytic Fractions exactly. Published line counts (ZL 1,876, IT2a
   1,873) and order counts (20,944,853; 20,026,079) must match exactly. Self test: a toy line
   [yk, ot, chy, yd] must give y mean 1/2, variance 1/4; `--mutate=drop` skips one hit and must make the run
   exit 1.
6. Draw-based (the only draw-based values): the 12 ZL cells of T611's simulated mean. T611 used 2,000 draws
   per cell (the published means are multiples of 1/2000; the T1006 plan names 2,000 draws). My own
   draws: random.Random(1256), 2,000 full within-line shuffles of the ZL lines (A and B, all and later),
   counting lines that open with y, t and ch. For each cell:
   - Mine: |my mean - analytic| <= 3 SE, SE = my per-draw SD / sqrt(2000). If a cell fails, one pre-declared
     follow-up of 20,000 opener draws from random.Random(12560) replaces that cell; both are reported.
   - T611's: |published T611 mean - analytic| <= 3 x (my per-draw SD / sqrt(2000)).
   - Also reported: the rule's 1% relative bound on the published column.
7. Two runs byte-identical (second run into the scratchpad, `cmp`).

## Verdict rule

supported if checks 1 to 6 pass; refuted if any fails under the parse that reproduces the most published
rows, with the first failing case as file:line; undecided if a check cannot run. After the blind pass I read
the reviewed code and may adopt its parse conventions; each adopted convention goes in the README as fitted,
not as independent confirmation, with the count change it makes. This plan is frozen once pushed.

## Checks I cannot run from the allowed sources

T632 also requires "exact agreement of the ZL input with T611". T611's line table is not among the allowed
sources, so I compare my ZL counts to the ZL rows of `t632.md` instead.

## Outputs

`results/t1256/`: plan.md, checks.csv (one row per check, failing cases as file:line), unstated.csv,
README.md (verdict, unstated-steps table, how independent), run logs. Home-folder paths written as ~/.
