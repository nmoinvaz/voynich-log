# T1353 plan: independent recount of T130 (frozen before any count)

Issue 956. Runner: surface-laptop-4, Python 3.10 standard library, one process, below-normal priority.
Solver hash (`git log -1 --format=%h -- solver`): 73d38a1c, built and up to date; the task does not use it.
Base: origin/main feece09e.

## Read before the blind pass

- Issue 956 body; the T130 section of results/t130_133.md (lines 1 to 7); the T130 and T127 rows of tasks.csv; the F128 row of findings.csv.
- My own handover notes from earlier recounts (shared loaders, not this task's code).
- Not read: scripts/t130_133.py, scripts/t127_129_092.py, results/t127_129_092.md, any import of them.
- While locating F128 I saw the F124 row, whose note says the finding reproduces only under the older reader (brace letters). It is a lead, not an instruction; it is tested as a toggle.

## Rule rebuilt from the report and task rows

1. Data: dl/ivtff/ZL3b-n.txt. A page is a `<fNN>` header block; its language is `$L=A` or `$L=B` in the header.
2. Lines: paragraph text loci (type letter P) in file order within a page.
3. Paragraph-initial line: a line holding `<%>` after stripping `<!...>` comments, or the page's first P line.
4. Pair: two adjacent P lines of the same page, neither paragraph-initial.
5. First glyph of a line: first unit of the cleaned line, a glyph being cth, ckh, cph, cfh, ch, sh or a single letter (`@NNN;` one unit).
6. Cleaning: strip `<!...>` and other `<...>` tags; `[a:b]` takes the first reading; `{..}` letters kept; `,` `.` and whitespace separate words; `<->` and `<~>` are not words.
7. Real share = pairs with equal first glyph / pairs.
8. Null: 200 draws; each draw permutes the first-glyph labels of the non-initial lines within each page and recounts the same adjacent pairs. Shuffled share = mean over draws of count / pairs. Ratio = real share / shuffled share. Lower-tail p = (draws with count <= real count + 1) / (draws + 1).
9. Call (from the T130 row): habit if ratio <= 0.8 with p < 0.01 in A or B; explained by paragraph openings if both >= 0.9.

## Values to match (target = results/t130_133.md)

| Language | Pairs | Real | Shuffled | Ratio | p |
|---|---:|---:|---:|---:|---:|
| A | 1,064 | 5.7% | 13.8% | .42 | .005 |
| B | 1,380 | 9.9% | 15.5% | .64 | .005 |

## Tolerances (fixed now)

- Pairs: exact integers.
- Real share: exact; round(100 * count / pairs, 1) equals the printed value.
- Shuffled share (draw-based): |own - target| <= 4 * sqrt(SE_t^2 + SE_o^2) + 0.0005. SE_o = sd of the 200 draw shares / sqrt(200). The report gives no SE and also used 200 draws, so SE_t = SE_o * sqrt(200/200) = SE_o. Tolerance = 4 * sqrt(2) * SE_o + 0.0005.
- Ratio (derived from the draw-based shuffled share): |own - target| <= 4 * sqrt(2) * (ratio * SE_o / shuffled mean) + 0.005.
- p: at the floor 1/201 (printed .005) matches a floor value; a floor target and an own p above the floor does not match.
- The share and ratio comparisons use integer counts and exact fractions where possible; SDs come from integer sums. No float `sum()` decides a threshold (Python 3.10, not compensated).

## Deciding rows

All ten values (pairs, real, shuffled, ratio, p for A and for B) plus the call. The call follows when at least one language has ratio <= 0.8 with p < 0.01 under the own run.

## Verdicts

- supported: every deciding value matches and the call follows.
- refuted: one deciding value fails under the judged reading; name the case (language, value, own versus target).
- undecided: a check cannot run.

## Judged reading

1. Blind pass: the rule above with the defaults in the toggle list. Reported as the blind result.
2. After the blind counts are committed, read scripts/t130_133.py and its loaders. Each step the report leaves unstated is taken from that code, listed in the README unstated-steps table with the value it takes and the measured effect of flipping it, and the numbers are judged under it.
3. If the reviewed code under today's loader no longer reproduces the printed report but does under the loader of the T130 commit, report both readings and flag it for the coordinator; do not choose silently.

## Toggles (blind pass flips each alone; defaults first)

| Key | Default | Alternative |
|---|---|---|
| glyph | multi-letter tokens (cth ckh cph cfh ch sh) | first character |
| initial | `<%>` or page-first P line | `@`/`*` locus marker; `<%>` only |
| loci | P loci only | every text locus |
| braces | `{..}` letters kept | word with braces dropped |
| unknown | a line whose first unit is `?` kept as glyph `?` | line dropped from pairs |
| pages | every `$L=A/B` page | only `f\d+[rv]\d?` pages |
| null | permute among non-initial lines | permute among all lines of the page |
| p | (hits+1)/(draws+1) | hits/draws |
| draws | 200 | 20 seeds of 200 and 20000 draws, reported beside the judged seed |

Judged seed strings: `1353:judged:A`, `1353:judged:B`. Draw order: draw outer, pages in file order inner, `random.Random(seed).shuffle` on the label list.

## Beside the judged number

- Exact null mean for each reading as a Fraction: sum over pages of pairs * sum c(c-1) / (n(n-1)).
- Spread over 20 seeds of 200 draws, and a 20000-draw lower-tail estimate with the z of the real count.

## Outputs

scripts/t1353_recount.py (blind), scripts/t1353_compare.py (reviewed conventions, toggles), results/t1353/{plan.md,checks.csv,unstated.csv,README.md}. Two runs byte-identical.
