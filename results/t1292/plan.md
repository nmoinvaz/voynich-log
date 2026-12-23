# T1292 plan: independent recount of T819

Written before any count.

## What was read first

results/t819/plan.md and README.md, the plan.md of T653, T661, T679 and T765, the data
headers, and findings.csv rows matching "F921". That match also showed the rows of F757,
F857 and F1199 (a rerun of T819 that reports a GC2a target of mean plus 25.4). No script,
log, run folder, CSV or other README of T819, T803 or a gated task was opened.

## Units (blind reading of the plans)

- IVTFF: paragraph-text loci (type P) on pages with $L A or B. Comments removed, `<->`
  and `.` and `,` split words, `[a:b]` reads a, `{xy}` reads xy. A word is readable if it
  is all a-z. A paragraph runs from `<%>` to `<$>`.
- Glyphs: ch, sh, cth, ckh, cph, cfh, else one letter. Classes: y, o, d, q, s, ch, sh,
  t (with cth), k (with ckh), p (with cph), f (with cfh), other.
- GC2a: each v101 sign is mapped to the EVA string that a plain alignment with ZL3b and
  IT2a words gives most often.
- T653: ZL3b copied three times. Eligible opening: first word readable and at least one
  later word readable. Gap = share of openings agreeing minus share of later words
  agreeing. A plant of k openings gives gap -k/N.
- T661: per paragraph, the exact law of the triple count over all class strings that keep
  lines 1, 2 and last and the adjacent-pair table. Pooled by convolution. Critical total
  is the smallest with upper tail under .01.
- T679: later adjacent lines (line 2 above 3 onward) whose classes are one of the seven
  pairs. Exchange pools: section, role, class. Statistic and plant as the T679 plan.
  If the planted share is under 0.5 the draw is not formula (no shuffle needed). The
  shuffle stops at 1,000 permutations if none reaches the planted share, else 10,000.
- T765: pairs, strata, Spearman and swaps as the T765 plan. A swap proposal takes a
  random line and a random other line of its stratum and keeps the swap if the
  correlation rises. Movable lines are those in strata with two or more lengths. One
  exchange null per section serves all copies.

## Steps

1. Count units. 2. Per gate, the fixed, binomial, weak (mean 30%) and, for T661, capped
plant, each with Random(819): 20 draws, then a large sample (or the exact law) for the
per-draw rate p. 3. Commit. 4. Read the reviewed code, list unstated steps, rerun under
its conventions in scripts/t1292_*. 5. Compare in checks.csv. Run twice and cmp.

## Sample sizes

T653 and T661 exact. T765: 4,000 plants per form and section, 50,000 null exchanges.
T679: 200 plants per form and reading.

## Tolerances

- Exact values (units, eligible counts, ceilings, targets, plant sizes) match exactly, at
  the quoted precision.
- A count c of n draws (n = 20 or 200; rates are c = n x rate): with p my per-draw rate
  from N draws and q = (Np+1)/(N+2), pass if
  |c - np| <= 3 sqrt(n q(1-q) + n^2 q(1-q)/N). With an exact p, q = p and no N term.
- Other draw-based values (mean accepted swaps): 3 standard errors from my draws, both
  sample sizes counted, plus half the last quoted digit.

## Deciding rows

- Every detection count and rate in F921 and in the two result tables of T819's README
  (original fixed, fixed seed 819, binomial, weak control, 200-draw binomial, fixed and
  capped).
- Whether each gated reading meets its bar (T819's count against the bar, and my counts
  agreeing within tolerance).
- F921's "0 to 3 triples under the ceiling", with the ceilings and targets, and T819's
  unit counts 3,939, 197, 158, 624 and 374.

Not deciding: unplanted false alarms, swap means and SDs, timing, and probabilities
quoted only in T819's prose. They are still reported.

## Verdict

Supported if every deciding row passes. Refuted if one fails under the reviewed code's
convention, with the case. Undecided if a check cannot run.
