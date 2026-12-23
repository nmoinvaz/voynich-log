# T1293 plan: recount T743's power for the null-side opening-pair units

Written before any count by this recount. Read so far: results/t743/plan.md, t743.md, units.md,
notes.md, F847, the issue, the plan.md files of the tasks whose units T743 lists (and t739's), and
the first lines of the IVTFF files to see their markup. No reviewed script, log or run file.

## What is counted

For every unit in T743's by-unit table that can be built from the plans and the IVTFF files:

- n, the number of pairs, and E, the exact expectation of the seven-pair total
  (y>o, y>d, o>q, d>q, s>q, q>ch, q>sh, upper first) under the unit's null;
- the observed total and p, for units whose logged side is excess or null (not for units T743
  lists as not read);
- the cut: the first total x with (1 + #null >= x) / (10,000 + 1) below the unit's level;
- the fixed gate: detections of 20 plants of round(1.3701 E);
- the binomial gate: 200 trials, each a fresh null copy, goal drawn from Binomial(n, 1.37 E / n),
  detected when the plant completes and p is below the level; also the number completed;
- the plant-free rate P(max(null draw, binomial goal) >= cut), from my 10,000 null draws and the
  exact binomial.

## Steps

One script, scripts/t1293_recount.py, standard library only, its own IVTFF parser. Python 3.14
with -I -B, one process, nice 10. (The issue text names surface-laptop-4 and Python 3.10; this run
is on the Mac.) Seeds are my own. A unit's random stream is seeded from its name.

The first pass uses the most natural reading of each unstated step and is committed before any
reviewed code is opened. A plant picks uniformly among all admissible moves (a swap inside a
stratum that raises the total without passing the goal) until the goal is met or no move is left.
A goal at or below the copy's total leaves the copy as drawn.

GC2a units need a v101 glyph map; the first pass uses a guess for the opening glyph only.
The mid-line units (T708, T730 (i)) need an alignment the plans name but do not define; the first
pass uses character positions.

After the first pass is pushed, T743's, T739's and the unit builders' code may be read. Every
convention taken from it is listed in unstated.csv with its effect, and units are judged under it.

## Tolerances

- Exact values: n, unit counts, calls, sides: equal. E: equal at two decimals.
- A detection or completion count k of N (N = 200 or 20): within 3 sqrt(N p (1-p)) of my count,
  p = (mine + 0.5) / (N + 1). The half count keeps the standard error above zero at 0 and N.
- A percentage printed by T743: the same rule on the underlying count, plus the printed rounding.
- Plant-free rate: 3 sqrt(p (1-p) / 10,000) with p as above, plus half a percentage point.
- Cut: within the range of x that are the first passing total when the level moves by 3 Monte
  Carlo standard errors, sqrt(level (1 - level) / 10,000), of my 10,000 draws.
- p of an observed total is not a T743 number; only its side of the level is compared.
- A unit's call (stands or weak) must match. Where my count's tolerance interval contains 160,
  either call is accepted, and any count of units built from calls may range over what those units
  allow. My own calls are printed beside.

## Deciding rows

1. The 18 logged null-side units: identity, side, n, E, binomial detections, call.
2. F847's numbers: 18, 6, 12; 53.5%; 46.5% and 35.5%; 21% and 22.5%; only quire C of hand 1 is
   testable in either reading (all twelve hand-1 quire units, n, E, detections); fewer than four
   testable quires for the drift rule; and, from its T1216 sentence, quire M at 200 of 200 in both
   readings.
3. T743's report: the same numbers where it states them, including 79.5% for quire A in IT2a.

Every other number (excess and not-read units, the 65 and 21 totals, Completed, Predicted, Cut,
Fixed) is compared and reported but does not decide. A failure there is still listed.

## Verdict

supported if every deciding value matches; refuted if one fails under the reviewed code's
convention, with a concrete case; undecided if a deciding check cannot run.
