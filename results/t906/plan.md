# T906 · Does an independent recount reproduce T890's first-line p/f pairs?

Review of T890 (F977). Written before any count. Inputs read: `results/t890/plan.md`, `README.md`,
and `results.csv` for the numbers to compare. T890's code is not read until the recount is done.

## Hypothesis

T890's adjacent p/f pairs (291 against 260.0 in ZL, 302 against 266.4 in IT2a), its t-word and
k-word rows and its exact p follow from its stated rule when recomputed without its code.

## Strongest alternative

The numbers depend on a choice the plan leaves open (markup, separators, page filter) or on a
slip in the code. Agreement to three figures from a separate DP, fit and convolution rules out a
slip. It cannot rule out a shared misreading of the plan, since one reader wrote both.

## Recount (own code, `scripts/t906_recount.py`)

1. First lines: loci of type `P` whose text opens with `<%>`, on folio pages `f<digits>[rv]<digits>?`.
2. Words split at `.`, `,`, `<->`, `<~>`; empty pieces dropped. Opener (first word) dropped.
   Slots are the rest. Lines under 3 slots dropped.
3. Marked: contains `p` or `f` (t words: `t`, no `p`/`f`; k words: `k`, no `p`/`f`).
   Lines with no marked slot are dropped from the statistic, the fit and the null.
4. Place weight by fifth: `int((i+.5)*5/n)`. Five weights fitted by iterative scaling so the
   expected marked count per fifth equals the observed one. Each line is an exact m-subset
   distribution with probability proportional to the product of place weights.
5. Per-line pair count distribution by DP over positions. Exact convolution over lines.
   `p` = P(A_null >= A_obs). `E` and `sd` from the line distributions. `O/E`, `(A+1.645 sd)/E`.
6. Beside rows: commas joined, k words, pairs by separator (space, comma, drawing gap), fifth
   shares.

## Unstated steps

The plan does not say how to read: glyph units (`cth ckh cph cfh ch sh`), apostrophes, ZL
`[a:b]` and `{..}` markup, `<!..>` comments, `@NNN;` codes, `?`, line-final `<$>`, the page
pattern, and which lines the fifth shares count. First pass uses the natural reading below. Each
step is then checked against the reviewed code, listed in `unstated.md`, and the numbers are
judged under the code's convention.

* Strip `<!...>` and `<$>`. `{x}` keeps its content. `[a:b]` takes `a`. `x'y` keeps the apostrophe
  inside the word. `@NNN;` is one glyph. `?` is a glyph. Glyph units do not matter for a
  contains-`p`/`f`/`t`/`k` test.
* fRos and any page not matching the folio pattern is out.

Only `[a:b]`, `{}` and the page pattern can change a mark. A sensitivity run takes `b` for `[a:b]`.

## Decision rule (from the task, fixed here)

Decisive numbers: lines, pairs, expected, p for p/f and t in ZL and IT2a (`results.csv`), and the
k rows of the README. Counts must match exactly. Expectations and p must match to 3 significant
figures (relative miss under 0.5%, and equal when rounded to 3 figures).

* supported: every decisive number reproduces, with unstated steps read from the reviewed code.
* refuted: a decisive number fails under that reading. Report the concrete case with file:line.
* undecided: a check cannot run.

An unstated step is a plan defect to list, not a failing check.

## Controls

Before scoring T890: (a) the DP is checked against brute-force enumeration of all placements on
random small lines; (b) the fit is checked for per-fifth match; (c) the convolution's mean and
variance are checked against the sums of line means and variances; (d) a Monte Carlo draw from
the null for one reading brackets the exact p. Exact means are used throughout. Monte Carlo is
used only in control (d).

Anything chosen after seeing results is labeled exploratory.
