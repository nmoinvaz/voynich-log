# T1018 · Independent recount of T885's short closing paragraphs

## Hypothesis
T885's counts follow from its stated rule when recomputed without its code:

| Reading | Pages | Last short | Expected | First short |
|---|---:|---:|---:|---:|
| ZL3b-n | 131 | 33 | 61.8 | 69 |
| IT2a-n | 136 | 49 | 64.6 | 64 |

## Sources of the rule
Only `results/t885/README.md`, the T885 row of `tasks.csv` (the rule filed on #488) and the T784 row
for how hand, language and quire are read. Before this plan was written I also read
`results/t885/plan.md` and the first lines of its `score.csv`, `coverage.csv` and `margins.csv`
(five rows of margins). No T885 or T784 script was opened. Scripts are read only after the recount.

## Rule as stated (reviewed task)
Numeric folios, hand 1 to 5, language A or B, outside quire 20, at least two paragraphs.
A paragraph is short if its P-line count is strictly below its own page mean. Ties stay in the
denominator. Under an exchange of lengths within a page, with k short of n paragraphs, either edge
is short with probability k/n. Expected count = sum of k/n. Upper p = exact P(X >= observed) for
the sum of independent Bernoulli(k/n), computed with rational arithmetic.

## Parse steps the plan leaves open, fixed here before any count (my reading)
| Step | My convention |
|---|---|
| Page | header line `<fNNN[rv]D*>`: digits, r or v, optional digits (f67r1, f102v2 count as numeric) |
| fRos and other non-numeric names | excluded |
| Hand, language, quire | `$H`, `$L`, `$Q` on the page header; quire 20 is `$Q=T` |
| Eligible | `$H` in 1..5, `$L` in A or B, `$Q` not T |
| Line | text line whose locus type starts with `P` (any second letter: 0, 1, b, c, r, t) |
| Comment lines | lines starting `#` ignored |
| Paragraph start | first P line on the page, any P line carrying `<%>`, any P line after one ending `<$>` |
| Paragraph end | a line carrying `<$>`, or the next start, or end of page |
| Paragraph length | number of P lines in it |
| Glyph units, apostrophes, `[a:b]`, `{..}`, commas, `<->`, `<~>` | not used: lengths count lines, not text |
| Locus markers `@ * + =` | not used for boundaries in the primary reading |

## Decision rule
supported: pages and counts (last short, first short) reproduce exactly in both readings, and
expected counts agree to 1 decimal. refuted: any of these fails under the conventions above or
under the reviewed code's convention (taken from its code after my recount), with a concrete
case. undecided: a check cannot run.
If my reading differs from T885's, I read its code, rerun under its convention, and judge under that.
Upper p is also recomputed and compared to 4 significant digits, descriptive only.

## Exploratory (labeled as such, not part of the decision)
Alternative boundaries from locus markers (`@P`/`*P` start, `=P`/`<$>` end) to show sensitivity.

## Checks
checks.csv holds one row per check: page counts, short counts, expectations, upper p, and per-page
agreement against `margins.csv` of T885 (read only after the recount). Every failing row lists
file:line of the first line of the paragraph or page involved.
