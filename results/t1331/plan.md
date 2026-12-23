# T1331 · Independent recount of T707's opening tie by place in the paragraph

Written before any count. Inputs read so far: T707's README, plan, gate and
tables files, its task row and F795. No T707 or T658 script, log or import has
been opened. Standard library only; `solver/` is not called (nothing to build;
`git log -1 --format=%h -- solver` is not needed).

## Question

Do the values in F795 follow from T707's stated rule when rebuilt by a second
reader? Readings: ZL3b-n (decides) and IT2a-n (beside).

## What would favor, what would refute

* Favors: every deciding value below matches under the tolerances, and the
  call (mixed; 1→2 untestable) follows from the recount's own gate and intervals.
* Refutes: one deciding value fails under the reviewed code's convention for
  every unstated step, with a concrete case (file:line, pool, count).
* Undecided: a check cannot run, or a deciding value matches only under a
  convention that the report and code both leave open.
* A mismatch that disappears when an unstated step takes the reviewed code's
  convention is a plan defect, listed in the unstated-steps table, not a
  failing check.

## Procedure

Two stages, kept apart.

1. **Blind.** Rebuild from the report alone, taking my own natural reading of
   every unstated step. Write `counts_blind.md` before opening any T707 or T658
   script or log. Mismatches are reported, not tuned away.
2. **Convention.** Read the reviewed code (read only, never imported or run).
   For each unstated step, adopt its convention in my own script, rerun, and
   judge the numbers under it. The adopted convention goes in the
   unstated-steps table with the blind choice beside it.

Controls first, output kept even if failed. If a control fails, no manuscript
score is reported.

Controls (toy data, in `controls.md`):

* C1 opener fixture: classes for hand-written first words.
* C2 role fixture: paragraphs of 1 to 7 lines give the edge counts the report's
  table implies (1→2 from 2 lines; 2→3 from 3; last from 4; middle from 5).
* C3 exact expectation equals the mean over all lower-opener permutations of a
  small pool.
* C4 page-multiplicity bootstrap draw equals the same draw on literally
  duplicated pages.
* C5 planted ties are recovered: a pool with a planted excess above its cut is
  flagged, and an unplanted shuffled pool passes at about 5%.

## Rule rebuilt

* Paragraph lines from the ivtff file; page, Currier language ($L) and section
  ($I) from the page header. No adjacency crosses a page or paragraph.
* Positions, each edge counted once: 1→2 (paragraphs of 2+ lines); 2→3 (3+
  lines); last = penultimate above final (4+ lines); middle = 3→4 up to the edge
  ending on the penultimate line (5+ lines).
* Seven pairs: y→o, y→d, o→q, d→q, s→q, q→ch, q→sh over 12 classes (q, ch, sh,
  o, d, y, s, t, k, p, f, other; bench gallows with their gallows).
* Pool = position × language × section. Exact E = sum over pairs and pools of
  (upper x count × lower y count) / pool size. O/E = O / E.
* Null: 10,000 exchanges of lower openers within pool, p = (1 + #null ≥ O) /
  10,001. Cut = smallest count with p < .05. Target = round(1.37 × E), ties to
  even. Margin = target − cut. Testable = target ≥ cut (a fixed-total plant is
  detected exactly when it is reached and clears the cut) and the plant is
  reached in 20 of 20 trials.
* Interval: 2,000 whole-page resamples; observed count and exact E recomputed
  with page multiplicity; 95% percentile bounds.

## Tolerances (fixed now)

Exact values match exactly:

| Value | Printed digits | Match |
|---|---|---|
| Edges, O (all scopes, pairs) | integer | equal |
| Exact E | 5 decimals | equal after rounding |
| Observed share, expected share | 3 decimals, % | equal after rounding |
| O/E from O and exact E | 5 decimals | equal after rounding |

Draw-based values match if |own − target| ≤ 4·sqrt(SE_t² + SE_o²) + h, with h =
half the last printed unit. SE_t is not reported by T707, so SE_t = SE_o ·
sqrt(own draws / target draws) = SE_o (same draw counts: 2,000 resamples,
10,000 exchanges). The tolerance is then 4·√2·SE_o + h.

| Value | Draws | SE_o | h |
|---|---|---|---|
| Interval bound (low, high) | 2,000 resamples | SD of the bound over 20 independent sets of 2,000 (seeds 13310 to 13329) | 0.000005 |
| Null mean | 10,000 | SD / sqrt(10,000) | 0.000005 |
| Null SD | 10,000 | SD / sqrt(2 · 10,000) | 0.000005 |
| Cut (integer) | 10,000 | SD over 200 bootstraps of the own null draws | 0.5 |
| Margin | 10,000 | as cut | 0.5 |
| Upper p | 10,000 | sqrt(p(1 − p)/10,000); both at the floor 0.00010 counts as equal | 0.000005 |
| Unplanted false calls, hits (of 20) | 20 | binomial, sqrt(20 · .05 · .95) = 0.97 | 0.5 |

Own reported bounds come from the first set (seed 13310). Own null uses seed
1331. No draw is shared with T707 (its seeds 707 and 1707 are not used).

## Deciding rows (ZL3b, both languages pooled)

| Position | Rows that decide |
|---|---|
| 1→2 | edges 711; O 23; observed share 3.235% (F795 3.24%); expected share 1.452% (1.45%); O/E 2.22840 (2.23); interval 1.38336 to 3.09479 (1.38 to 3.09); margin −2, not testable |
| 2→3 | edges 649; O 164; observed 25.270% (25.3%); expected 18.735%; O/E 1.34882 (1.35); interval 1.22503 to 1.47048 (1.23 to 1.47); margin +32, testable |
| Middle | edges 1,459; O 373; observed 25.565% (25.6%); expected 14.228%; O/E 1.79687 (1.80); interval 1.66957 to 1.92379 (1.67 to 1.92); margin +57, testable |
| Call | mixed: middle testable, 1→2 not testable, 2→3 interval wholly below the middle interval |

Beside, reported but not deciding: the last position (87/492, O/E 1.61, 1.37 to
1.81, +9); A and B apart; the seven pairs singly; IT2a; T705's cross-break
comparison (its edge definition is not in the report); null mean and SD; plant
reach and unplanted false calls.

## Verdict

* supported: every deciding value matches under the tolerances (stage 2) and the
  recount's own call is mixed.
* refuted: one deciding value fails under stage 2, reported with a concrete case.
* undecided: a deciding check cannot run.

Anything chosen after seeing a result is labeled exploratory.
