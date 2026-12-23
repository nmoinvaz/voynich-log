# T1259 · Independent recount of T725

Issue #862. Written before any count. Python 3.10.0 standard library, one process, below-normal priority.
Solver commit 73d38a1c (built, not used).

## Sources

Read before the blind pass: results/t725 README.md, plan.md, gate.md, tables.md; F807, F817, F1198; the closing
comments of #318, #328, #705 and #774. No T725 or T715 script, and no observed.json, has been opened.

## Order

1. Commit this plan.
2. Blind pass: counts from the documents plus the guesses below. Commit.
3. Read the reviewed code. Adopt its convention for each unstated step, list it, and recount. Commit.

## Guesses for the blind pass

- ZL3b-n, IT2a-n and GC2a-n from the ledger's dl/ivtff. Section is the page's `$L`; every page with a P locus.
- A line is one P locus. A continuing line is one that does not end its paragraph (no `<$>`).
- Words split at `.`, `,` and `<->`; `[a:b]` takes `a`; braces and other `<...>` are dropped.
- A readable word is all a-z. Unreadable words leave the line; the opener is the first readable word.
- GC2a needs a v101 to EVA table, which the documents do not give. Take it from the project's reader.
- First glyph is cth, ckh, cph, cfh, ch, sh or one letter. Closing unit is the longest ending of the rest that
  matches `[ao]?i*[nrlmsg]` or `y`.
- Stated by the plan: at least 4 readable words; tested at 30 or more openers; two-sided p is twice the smaller
  inclusive tail, at most 1; Benjamini-Hochberg at .05 per reading and section.

## Scope and rule

Decisive: the B continuing-line cells of ZL3b, IT2a and GC2a in tables.md, their gate rows, and every number in
F817 and in the issue's hypothesis. Beside, reported but not deciding: A, paragraph-final words, the tables
without paragraph-first lines, and the A and Final gate rows.

Exact, compared at the printed precision: every count, ratio, share, excess, expected count, p and BH-p (the null
is computed in exact integers, so no p here is draw-based).

## Tolerances for the draw-based values

The only draw-based values are the gate's Found, Other-risers and Noisy (20 trials each). I draw T = 400 trials
per cell from my own seed, `Random("t1259:<sample>:<cell>")`.

- Found and Noisy: q = (hits + .5) / (T + 1). Tolerance is 3 * sqrt(20 q (1 - q)) around 20 * hits / T.
- Other-risers: v = variance of the per-trial count over my T trials, floored at (.5 / (T + 1)). Tolerance is
  3 * sqrt(20 v) around 20 * mean.
- The testable or untestable call must agree wherever |20 q - 16| exceeds the tolerance.

Words, Expected-openers, Added and Lines are exact. Completed must be 20.

## Verdict

supported if every decisive exact value matches under the reviewed code's conventions and every decisive
draw-based value is within tolerance. refuted if one fails under that reading, with a concrete case. undecided if
a check cannot run.
