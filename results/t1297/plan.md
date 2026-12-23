# T1297: recount of T636's gallows lines by paragraph role (#900)

Written before any count. Sources read: issue #900, results/t636/plan.md,
README.md and tables.md, and finding F714. No T636, T635 or T586 script or
other output is opened until the first pass is committed and pushed.
Python 3.14 standard library (`-I -B`), one process, nice 10.

## What is counted

A gallows line is a line whose first glyph is a gallows. Count consecutive
lines where both are gallows lines, apart within and across paragraphs, in
Currier A and B, ZL3b-n and IT2a-n. Nothing is read or decoded.

## Parse steps (first pass)

1. Read `dl/ivtff/ZL3b-n.txt` and `IT2a-n.txt`. A page header gives `$L`
   (Currier section) and `$I` (illustration type). Keep pages with `$L` A or B.
2. Keep loci whose type code begins with P (P0, P1, Pb, Pc, Pr, Pt), in file order.
3. A paragraph starts at a line holding `<%>`, after a line holding `<$>`, or at
   a page's first kept line. A line is past its first line otherwise.
4. Strip every `<...>` mark. Take the first reading of `[a:b]`. Drop braces and
   apostrophes. Turn `@nnn;` into one unknown sign. Lower-case. Skip leading
   `.` and `,`.
5. The opening is the longest of cth, ckh, cph, cfh, ch, sh that starts the
   line, else one character. A line with no character left is dropped. An
   unreadable opening stays in place as a non-gallows opening.
6. Gallows openings: k, t, p, f, cth, ckh, cph, cfh.
7. Pairs are successive kept lines of one page. The pair is within if the lower
   line is past its first line, else across.
8. Roles, in this priority: only, first, last, second, middle.

## Nulls

- type: exchange whole lines within Currier section, `$I` and role.
- page: within page and role.
- merged: within page, all roles together; the within/across flag travels with
  the line that lands below.

Positions stay fixed. Each null gets 20,000 draws from its own
`random.Random` seeded with the string `t1297|reading|section|null`. The
recount of an expected count is the mean over these draws; O/E uses that mean.
The exact pool expectation is also computed and reported beside it.
p is (1 + draws at or below O) / (draws + 1).

## Calibration

For the type and page nulls, per reading and section: 20 further permutations.
In each, count the unmodified text and, for within and across apart, a copy
with ceil(n/2) of its n target pairs broken by swapping a random endpoint of a
target pair with a non-gallows line of the same pool, taking only swaps that
make no new target pair and do not overshoot. No target pair or no swap left
before the goal counts as a miss. Detection is O/E < 0.7 and p < 0.01. A cell
passes with at least 18/20 planted and at most 1/20 unplanted detections; a
null is scored for a section and boundary only if both readings pass.

## Tolerances, fixed now

SE is the standard deviation over my draws divided by sqrt(20,000), as written.

| Value | Match |
|---|---|
| Observed counts, pass/fail, decision labels | exact |
| Expected count from exchanges | abs(T636 - mine) <= 3 SE |
| O/E | abs(T636 - mine) <= 3 SE x O / E^2 |
| p | abs(T636 - p) <= 3 sqrt(p (1 - p) / 2,000), with my p; 2,000 is T636's draw count |
| Planted and false detections out of 20 | abs(T636 - mine) <= 3 sqrt(20 q (1 - q)), q = mine / 20 |
| Movable share (percent) | equal at the two printed decimals |

No allowance is added for T636's printed rounding.

## Deciding rows

These are the values of the hypothesis and of F714's main line:

- B, type null, within and across, both readings: O, E, O/E, the label
  "position sufficient" (both readings detect or both ratios in [0.85, 1.15],
  by the plan's rule) and the calibration pass.
- B across, ZL3b and IT2a: E under merged roles; E under the page null.
- A within, type null, both readings: O, E, O/E, the label "avoidance" and the
  calibration pass.
- A across, type null: withheld because calibration fails.

Every other number in tables.md, README.md and F714 is compared and reported in
checks.csv but does not decide: page-null cells not listed above, directed
pairs, p, control counts, movable shares. The ten directed pairs per section
are taken as listed in tables.md, without reselection.

## Decision rule (issue #900)

Supported if every deciding value matches. Refuted if one fails under the
reviewed code's convention, with a concrete case. Undecided if a check cannot
run. Where the plan leaves a parse step unstated, the reviewed code's
convention is read after the first pass is pushed, listed in unstated.csv and
used for the judged pass. A value failing only because a tolerance proves tight
is still reported as failing.
