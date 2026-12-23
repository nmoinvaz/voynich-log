# T1511 plan: recount of T639 (#1114)

Written before any count. Python standard library, one process under nice.

## Read before the blind pass

The issue, the T636, T639 and T1511 rows, F716, results/t636/ and
results/t639/ (README, plan, tables). The module docstrings of
scripts/t639_direction.py, t636_roles.py, t635_adjacent.py,
t635_boundaries.py, t586_openings.py, t586_graph.py, t586_report.py and
t637_openings.py. They name plans and state no rule. No script body, and no
results/t586 or t635 file. The loader is therefore rebuilt from the IVTFF
format; results/t636/tables.md gives anchors (q above ch counts and
expectations).

## Parse

1. ZL3b-n.txt and IT2a-n.txt. Page header gives $L (section A or B) and $I.
   Pages without $L A or B are dropped.
2. Keep loci of type P (any @, +, *, = prefix). A paragraph starts at <%>
   and ends at <$>. Lines of a page in file order.
3. Drop <...> comments and tags, turn @nnn; into ?, take the first reading
   of [a:b], keep the letters inside {...}. Split words on . , and space.
4. Opening glyph: cth, ckh, cph, cfh, ch, sh, else the first character of the
   first word. A line with no word is dropped.
5. Role by priority: only, first, last, second, middle.

## Counts

- Pools: (page, role). Whole lines exchanged within a pool, positions fixed.
- Pairs: lines i, i+1 (and i, i+2) of one paragraph.
- Expectation: sum over position pairs of pool frequencies, without
  replacement inside one pool.
- R1, R2, weights, p = (1 + count >= observed - 1e-12) / 2001, Random(639)
  per reading and section: as in results/t639/plan.md.
- Target = nearest integer to 2 x expected q above ch. 20 ordered and 20
  clustering texts per cell, continuing the same stream, as that plan says.
- Ordered call: R1 > 0 and R2 > 0, both p < .01.
- Controls are computed; the manuscript contrasts are not scored unless all
  required cells pass.

## Tolerances

- Targets, expected counts, observed counts: exact to the last printed digit.
- Counts out of 20 (completed, R1, R2, both): |T639 - recount| <=
  4 sqrt(SE_t^2 + SE_o^2) + 0.5, SE = sqrt(20 p (1-p)), p = k/20. Where either
  k is 0 or 20, both SE use pbar = (k_t + k_o + 1)/42.
- Gates (ordered >= 18, clustering <= 1): a cell outcome matches if it is the
  same, or if it differs while the count is within the tolerance above.
- A value that depends on set order is run at hash seeds 0 to 4 and judged by
  the spread.

## Deciding rows

Per cell (2 readings x 2 sections): expected q above ch, target, completed
(both controls), R1, R2 and both (both controls), and the two gate outcomes.
F716's ranges and 0/20, the control-failed outcome and the withheld
manuscript decide too. Observed counts and other T636 anchors, and prose
checks, do not.

## Decision

supported if every deciding row matches and the control outcomes and the
call follow; refuted if one fails, with the concrete case; undecided if a
check cannot run.
