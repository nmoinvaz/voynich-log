# T1327 plan: recount of T712 (F800)

Written before any count by this recount.

## Read before the counts

- Allowed: `results/t712/t712.md`, `plan.md`, `notes.md`, T712's `tasks.csv` row, F800, issue #930.
- Also seen, outside the allowed list, by a text search of `tasks.csv` and `findings.csv`: the task
  rows of T658, T662, T668, T701, T707, T743, T1293 and findings F740, F760, F1301, F1385. They
  give T658's opening classes, T668's hand totals and some T1293 parse notes. No script or output
  file of T712 or T658 was opened.

## Parse

1. Readings: `dl/ivtff/ZL3b-n.txt` (primary), `IT2a-n.txt`.
2. Page header `<fNN> <! ...>`: `$H` and `$I` from the reading's own header, quire `$Q` from ZL3b's.
3. Keep loci whose type starts with `P` (P0, P1, Pb, Pc, Pr, Pt). Drop labels, circles and rings.
4. A paragraph opens at `<%>`, or at the first kept line on a page or after `<$>`. It closes at
   `<$>` or at the end of the page.
5. Line opening: remove `<...>` tags, read `[a:b]` as `a`, drop `{` `}`, drop leading `.` `,` and
   spaces, lower-case. Class is `ch`, `sh`, else the first character if it is one of `q o d y s`,
   else other. Unreadable openings stay as lines of class other.
6. Groups: hand 1 with `$I=H`; hands 2 and 3 all sections; other hands dropped. Group is
   (hand, quire). Gated if at least 20 paragraphs and 50 lines.

## Counts

- Pairs (above, below): y>o, y>d, o>q, d>q, s>q, q>ch, q>sh, over every pair of adjacent lines
  within a paragraph.
- E: exact expectation when the middle lines (all but the first, second and last) are permuted
  uniformly within each paragraph. Per pair and in total.
- Null: 10,000 middle-line shuffles per group, seed string from reading and group.
  p = (number of draws >= O, plus 1) / 10,001.
- Raw share O/pairs, expected share E/pairs. Folio order: ordinal of the quire's first page in ZL3b.
- Planted ratio: 647 over the exact E on all paragraphs of ZL3b (every hand and section).
- Gate: target = round(ratio x E). Cut = smallest total with p < .05 in the group's null. 20 fresh
  shuffles; in each, swap two middle lines of a random paragraph, keep the swap if the total does
  not fall, until total >= target or 100,000 tries (completed). Detected: completed and
  total >= cut. False: unplanted fresh shuffles with total >= cut. Testable if detected >= 16.
- rho: Spearman with average ranks between quire number (A = 1) and log O/E over testable quires.
  Interval: 2,000 quire resamples, constant columns dropped, 2.5 and 97.5 percentiles.
- Heterogeneity: H = sum (O - rE)^2 / s^2, r = sum O / sum E, s^2 the variance of the quire's null.
  p: share of 10,000 simulated H >= H, totals rE_q + (N_q - E_q), N_q drawn from the quire's null
  draws (independent draws), r re-estimated per draw.
- Call: drift if the interval excludes 0; else level if p > .2; else mixed. Fewer than 4 testable
  quires: no call.

## Tolerances

- Exact values (paragraphs, lines, pairs, O, testable set, planted total, quire numbers, folio order,
  rho, calls) match exactly. Printed deterministic values (E, O/E, shares, ratio) match after
  rounding to the printed digits.
- Draw-based values (p, gate cut, detected, completed, false, H, H's p, interval bounds): within
  3 Monte Carlo standard errors of my own draws plus half the last printed digit. Standard errors:
  binomial for p and the gate counts; the spread over independent replicate runs for the cut, H and
  the interval bounds. These decide.
- Issue #930 words a looser allowance (4 standard errors of the difference, sqrt(2) x own SE at
  equal draws, plus half the last digit). The instruction for this run says 3 own SE. Both are
  computed; `pass` uses 3, `pass_issue` uses the issue's. A disagreement between them is reported.

## Deciding rows and verdict

Deciding: every manuscript value F800 states (ZL3b quire set and O/E, pooled O/E, rho, interval,
call, heterogeneity p, quire F's paragraphs and p and it being the only quire at p >= .05, IT2a's
mixed call and p, hand 2's M and N O/E and p, hand 3 untestable, the gate's 20 detections and 0-2
false in testable quires) and the ZL3b hand 1 per-quire rows of the report. All other rows of the
report are compared and listed but do not decide. The shift-model tables are out of scope.
F800's later comments from T743 and T1216 are not T712's values and are not compared.

Supported if every deciding value matches and the call follows. Refuted if one fails under the
reviewed code's convention, with the concrete case. Undecided if a check cannot run.

## Run

`nice -n 10 python3.14 -I -B scripts/t1327_recount.py`, twice, outputs compared with `cmp`.
