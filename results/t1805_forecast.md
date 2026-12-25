# Forecast: can a named pharmacopoeia be found in the recipe section's heads and lengths? (T1805)

Command: `python3.14 -B -s scripts/t1805_align.py run <voynich-research checkout>`, exit 0. Planted sections only,
seeds 100 to 119, T889's ZL3b layout. Plan: `results/t1805/plan.md`. Found means p <= .01 against 99 block-permuted
books. **No level can be used: the positive control fails.**

## Gate dry run

| control | Antidotarium | Circa instans | bar | passes |
|---|---:|---:|---|---|
| clean plant (whole book, no length noise, no lost sheet) found | 4/20 | 10/20 | at least 18 | no |
| fillers only, no book, found | 0/20 | 0/20 | at most 1 | yes |

A follow-on gated on this would stop at control-failed.

## Strongest competitor

A drifting head habit in the same layout, aligned to the true book.

| competitor | book | found at .01 | found at .05 | bar at .01 |
|---|---|---:|---:|---|
| drift .67 .5 | Antidotarium | 0/20 | 0/20 | at most 1 |
| drift .67 .5 | Circa instans | 1/20 | 2/20 | at most 1 |
| drift .9 .5 | Antidotarium | 0/20 | 0/20 | at most 1 |
| drift .9 .5 | Circa instans | 1/20 | 2/20 | at most 1 |

It stays under the bar, but the plants are found hardly more often.

## Weakest effect

| entries kept | length noise | Antidotarium .01 | .05 | own paragraph | Circa instans .01 | .05 | own paragraph |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | .3 | 1/20 | 2/20 | 10% | 3/20 | 6/20 | 17% |
| 1 | .6 | 1/20 | 4/20 | 12% | 3/20 | 6/20 | 12% |
| .75 | .3 | 0/20 | 1/20 | 7% | 0/20 | 1/20 | 10% |
| .75 | .6 | 0/20 | 0/20 | 2% | 0/20 | 2/20 | 6% |
| .5 | .3 | 1/20 | 1/20 | 1% | 0/20 | 3/20 | 2% |
| .5 | .6 | 0/20 | 0/20 | 2% | 0/20 | 1/20 | 2% |

The usable bar was 16 of 20. The best level reaches 3. Once a quarter of the entries are dropped, plants are found
about as often as fillers.
