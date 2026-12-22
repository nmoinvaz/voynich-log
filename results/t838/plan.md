# T838 plan: could each small-count test have reached its favoring bar?

Records audit. Written before any floor is computed. Nothing is rerun and no new draw is made.
`findings.csv`, `tasks.csv` and the result folders are read, not edited.

## Hypothesis

Besides F709, no finding F600 to F924 had a favoring side its data could not reach. For each finding whose rule
favors at a p bar and whose deciding count is small, the lowest attainable p is under that bar.

## What would favor it, what would refute it

* Favors: every in-scope finding has a floor under its bar, or a stored run shows p under the bar was reached.
* Refutes: any finding other than F709 whose floor is above its bar, or whose null cannot move.
* Alternative: a few small-count tests, such as the one-pair F709 case, sit at or above their bar. The hunt for
  them is the test. A stored file can show a floor by arithmetic alone, so the evidence can deliver both outcomes.

## Units and how they were chosen

The unit is a finding. All 325 findings F600 to F924 were read (rule in `tasks.csv`, key numbers and caveats in
`findings.csv`). `screen.csv` lists every one with an in-scope flag and a reason. The screen was done by reading,
before any floor was computed, but after the coordinator's notes and T818 had pointed at F709. Three floors were
seen while screening (F642's f76r column, F840's null spread, F721's best attainable z). They are named as such
in `items.csv`.

In scope when all of these hold:

1. The rule has a favoring side stated as p under a bar, a z bar, or an exact tail. A z bar counts as a p bar and is
   flagged `z`. Rules decided only by an interval, a count of hits or a power gate are out of scope.
2. The count the favoring side rests on is 5 or fewer, or the candidate pool the count is taken over is 10 or fewer.
   A pool is the set of candidates, pairs, lists or groups the test counts over, not strata such as hands.
3. The favoring side is the effect side (p under the bar), not the null side.

Findings with an exploratory or audit verdict and no registered bar are out of scope. Near misses are listed in
`screen.csv` with the reason they were left out.

## Floor

The lowest p the test can output on its own data.

| Kind | Floor |
|---|---|
| draws | 1 / (N + 1) for the stored count N, when the script's formula is (1 + hits) / (N + 1) |
| exact | (orders tied with the best possible) / (all orders), by combinatorics |
| point null | 1.0 when the stored null SD is 0, since no total can exceed the expectation |
| no pairs | 1.0 when the stored unit count is 0 |
| stored | an upper bound on the floor: a stored run reached p under the bar (planted or real) |
| z | the largest attainable z from the stored table, against the z bar |

A floor needs a stored null or a closed form. If neither exists the class is `cannot tell`.

## Classes

* reachable: floor under the bar.
* unreachable: floor at or above the bar.
* cannot tell: no stored null and no closed form.

A finding can have several sub-units (lists, readings, manuscripts). Pre-registered handling:

* Finding class = unreachable if the rule's deciding unit (the primary reading, with every part the rule names)
  cannot reach the bar. = reachable if the rule can be met through units that can reach it, with the number the rule
  needs. Otherwise cannot tell.
* Every unreachable sub-unit is also listed and counted, but only the finding class enters the verdict.

## Controls (run first, output kept)

* C1: F709's IT2a floor from the stored numbers (101 of 2,001 draws, one possible pair) must come out above its bar .01.
  It is the known unreachable case.
* C2: F718's stored exact p (6.8e-12, `findings.csv` F718) must come out reachable under its bar. It is a known
  reachable case.
* C3: brute force over all 5,040 orders of 7 entries, on random offset histograms, must tie at least 14 orders
  (7 rotations by 2 reflections) with every order. This checks the data-independent f76r floor.
* If C1 or C2 fails, no other row is scored.

## Checks that can fail

Every parsed number is compared with the number in `findings.csv` or the cited file. Every cited snippet must be found
in its file. The draw formula is checked against the producing script. The script exits non-zero on a failed check.

## Decision rule

* supported: no finding other than F709 has class unreachable.
* refuted: at least one finding other than F709 has class unreachable.
* undecided: a `cannot tell` row would decide it, which cannot happen if any row is unreachable.

Limits: no verdict is edited. No statistic is recomputed other than a floor. Nothing is scored on the Voynich text.

## Amendment after the controls ran (kept, not edited above)

C3 as filed asked for at least 14 tied orders, from T476's log (rotation x reflection). The run found 42 tied
orders for every histogram tried. The ranks can be shifted and multiplied by any unit mod 7 without changing the
entropy of the offsets, so the group has 7 x 6 = 42 members (`results/t476/f76r_exact.json` also stores 42 ties).
The f76r floor is therefore 42/5040 = .00833, not .00278. The class (unreachable at bar .001) is unchanged. The C3
check now asserts 42 as well as the filed 14.
