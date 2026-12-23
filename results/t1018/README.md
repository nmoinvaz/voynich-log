# T1018 · Independent recount of T885's short closing paragraphs

**Supported, under the reviewed code's paragraph convention.** The recount rebuilds the pages,
paragraph lengths, short-last counts, exact expectations and exact upper p from the data alone, in
the standard library with exact rational arithmetic. Every figure in T885's README table is
reproduced, expectations to 2 decimals and p to every printed digit. No Monte Carlo draw is involved.

My own first reading of the plan differed on one ZL3b page (below). The plan leaves that parse step
unstated. As the task directs, the verdict is judged under the reviewed code's convention, and the
gap is reported as a plan defect, not as a failing check.

## Result

| Reading | Edge | Pages | Short | Expected | T885 | Upper p | T885 p |
|---|---|---:|---:|---:|---|---:|---|
| ZL3b | last | 131 | 33 | 61.7817 | 33 / 61.78 | .9999999891 | .9999999891 |
| IT2a | last | 136 | 49 | 64.6167 | 49 / 64.62 | .9985173624 | .9985173624 |
| ZL3b | first | 131 | 69 | 61.7817 | 69 / 61.78 | .1026653925 | .1026654 |
| IT2a | first | 136 | 64 | 64.6167 | 64 / 64.62 | .5813469709 | .5813470 |

Variable pages (0 < k < n): 119 and 127. Adjacent pairs: 251 and 282. The margin tuples hash to
T885's SHA256 for both readings, and all 268 per-page margins (paragraphs, below-mean count) in
`results/t885/margins.csv` match.

[checks.csv](checks.csv): 37 checks under the reviewed convention, 0 fail.

## Order of work

1. [plan.md](plan.md) written and hashed (`plan.sha256`) before any count. Before writing it I had
   read T885's README, its plan.md and five rows of its margins.csv. No script of T885 or T784 was opened.
2. Recount under my own convention (`score_marks.csv`).
3. T885 outputs compared page by page. One page differed.
4. Reviewed code read to find its convention. Recount under it (`score_bracket.csv`). Verdict taken from it.

## Unstated-steps table

| Step | Plan says | My first reading | Reviewed convention (used for verdict) | Effect |
|---|---|---|---|---|
| Paragraph bounds | "P-line count" of a paragraph | new paragraph at a `<%>` line, after a `<$>` line, or at page start | paragraph runs from a `<%>` line to a `<$>` line; P lines outside any such span are not counted | ZL3b f84v only: lines 5148-5158 (two `@Pb` blocks, no marks) form a 5th paragraph of 10 lines under mine. Last-short 34 against 33, expectation 61.88 against 61.78, p .99999997. IT2a unaffected (its f84v marks them) |
| P-line subtypes | "P lines" | any `P?` locus (0, 1, b, c, r, t) | same | none |
| Paragraph marks across readings | "differ in their paragraph marks" | | | IT2a has 28 single-line paragraphs; ZL3b lacks `<%>` on 26 of them, so they merge into the paragraph above (f9r.10, ZL3b-n.txt:429). IT2a gives each its own paragraph (IT2a-n.txt:256). Both conventions give the filed counts |
| Numeric folio | "numeric folios" | `f` digits `r`/`v` optional digits (f67r1 counts) | any `f[0-9a-z]+` name | none: dropping the filter adds no page, since fRos and the like lack hand, language or two paragraphs |
| Hand, language, quire | "hands 1 to 5 with a language, outside quire 20" | `$H`, `$L`, `$Q` of the page header; quire 20 is `$Q=T` | same | none |
| Short | "strictly fewer than page mean" | integer test `len*n < total` | same | none, no float ties |
| Expectation | "exact expectation under an exchange" | sum of k/n over pages | same | none |
| Glyph units, apostrophes, `[a:b]`, `{..}`, commas, `<->`, `<~>` | not mentioned | unused | unused | none: lengths count lines, not text |
| Locus markers `@ * + =` | not mentioned | not used for bounds | not used | see exploratory |

The paragraph-bounds row is the plan defect. A reader who counts every P line gets a different ZL3b
last-short count (34 against 33) from the plan text alone. The plan should say that only lines inside
`<%>` ... `<$>` count.

## Failing cases under my first reading (file:line)

13 of 36 checks fail, all from one page: ZL3b f84v, header `dl/ivtff/ZL3b-n.txt:5096`, unmarked block
at `dl/ivtff/ZL3b-n.txt:5148`. See `checks.csv`, rows with boundary `marks`. They are listed for
completeness. They do not enter the verdict.

## Exploratory (not part of the verdict)

Boundaries taken from locus markers (`@P`/`*P` start, `=P` or `<$>` end) give 133 and 138 pages,
last-short 35 and 50, expectations 62.27 and 65.23, upper p .99999993 and .99803. The counts are
sensitive to this step. The direction does not change: the last paragraph is short less often than
expected. See `score_locus.csv`.

## Limits

Only T885's counts, expectations and upper p were recomputed. Its gate (plant, power, null calls,
swapped-end mutation) was not rerun. Why short last paragraphs are rarer is not examined here.

## Replay

From `~/w621`, standard library only:

```sh
for b in bracket marks locus; do nice -n 10 python3 -I -B scripts/t1018_recount.py dl/ivtff results/t1018 --boundary=$b; done
nice -n 10 python3 -I -B scripts/t1018_checks.py dl/ivtff results/t885 results/t1018
```

Two full runs into separate folders were byte-identical (`sha256.txt`).
