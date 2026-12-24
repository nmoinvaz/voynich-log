# T1782 plan (issue #1388)

Do languages lose word link when merged as hard as the Voynich? A powered rerun of T1781. Measure
only. This version is committed before any count or link value under the new seeds.

## Kept from T1781

Everything in `results/t1781/plan.md` at cf59e178, including its amendment, except the two items
below:

- Inputs and hashes, the matched merge, the random classes, the planted Latin, and s set per text
  and seed from type counts so that 60 to 65% of types are removed.
- The 65 deciding languages listed there (at least 90% of letters `a` to `z`). All 77 are reported
  beside. IT2a decides and ZL3b does not.
- `scripts/t1782_*` import T1781's scripts unchanged and set the seeds and output folder.
- Solver built from origin/main, solver commit 73d38a1c. No script here calls it.

## Changed

| Item | T1781 | T1782 |
|---|---|---|
| Pick seeds | 1781 to 1785 | 1786 to 1790 |
| Control bar | planted G at least 1.3 | planted G at least .3 above raw Latin G, same merge and seed |

The new planted and random-class seeds follow from the pick seeds, as before (seed + 10000 and
seed + 20000).

## Gate and power forecast

| Item | Bar |
|---|---|
| Deciding languages reaching 60 to 65% | at least 40 |
| IT2a A and B reach the range | every seed |
| Planted G minus raw Latin G | at least .3 in 5 of 5 seeds |

Any item short: **control-failed**, and the languages and manuscript are not scored.

Forecast: on T1781's seeds the margin was .50 to .68, so a pass is expected. The bar was set with
those values seen, on the same Latin text. The gate is a floor check on this merge, not a fresh
test of it. Planted Latin also starts from less link than raw Latin (0.13 against 0.36), which is
part of why its ratio G is higher.

## Decision

Over IT2a's median G in A and in B and the deciding languages' median G:

| Verdict | Rule |
|---|---|
| supported | A and B each above the deciding languages' 95th percentile |
| refuted | A or B at or below the deciding languages' median |
| undecided | anything else |

Abstain: **undecided** if an IT2a G is undefined, if fewer than 40 deciding languages have a G, if
two runs differ, or if an input hash differs.

## Not deciding

- The Voynich under random classes, 5 seeds.
- ZL3b under both merges.
- All 77 languages, and raw Latin's own G.
- How many deciding languages have median G above 1.

## Order and runs

`scripts/t1782_run.sh count`, committed; then `gate`, committed; then `score`. Each step runs twice
at `nice -n 10`, one process, with `PYTHONHASHSEED` 0 and 1, and the outputs are compared byte for
byte.
