# T1555: recount of T290

## Verdict: refuted, on the swap weights only

T290's rule says each swap is weighted by 1 plus "the number of ordered pairs of distinct ZL B word
types it links". The code counts every position where the swap links a pair, so a pair linked at two
places counts twice. Three of the 43 logged weights do not follow from the stated rule.

| Swap | Logged (results/t290.md:1) | Distinct pairs, plus 1 |
|---|---:|---:|
| e>ee | 497 | 415 |
| ee>e | 497 | 415 |
| ee>eee | 83 | 81 |

A concrete case: `e>ee` turns `cheeo` into `cheeeo` at either of two positions. That is one pair of
types, counted twice (scripts/t290_favorites.py:29-34).

Everything else reproduces. Under the code's conventions, counting per position, every printed value
in results/t290.md matches exactly: 43 weights, the Voynich row, all 40 trials, the best setting and
the three test seeds. checks.csv has 957 rows, 95 deciding. The only 3 that differ are the weights
above.

## Does the call depend on it

Exploratory, run after seeing the results. With distinct-pair weights and otherwise the code's
conventions (pairs_run.json, pairs_checks.csv):

| Value | T290 | Distinct-pair weights |
|---|---:|---:|
| Mean S79 misses on test seeds | 6.33 | 6.33 |
| Page style bar held | 3/3 | 3/3 |
| Rise bar held | 3/3 | 3/3 |
| Curve bar held | 1/3 | 0/3 |
| Call | not supported | not supported |

The best setting differs, as expected for a different random path. One deciding value is outside
tolerance: mean D at 1,536 (1.5400 against 1.4865, tolerance 0.0487). The vocabulary gap stays:
types per word, existing words, existing forms and next-glyph entropy are missed in all three seeds.
Line-start marking is missed in none.

## First pass

The first pass (commit ddd42be8, blind_run.json, blind_checks.csv) followed plan.md as written, before
T290's code was opened. It also ended "not supported". 19 deciding values differed: the 3 weights, the
11 best-setting values, 4 test means (share, median start, median word, S79 misses 9.0 against 6.3)
and the page style bar. These come from the unstated steps below. Their effects were not separated.

## Unstated steps

See unstated.csv. The judged run takes the code's side on each.

- The search is a hill climb from the best trial so far, not draws around REGLAGES.json.
- The search seed is 20261222.
- Ties use S79 distance plus drift distance.
- Test seeds use 8 shuffles, like the search.
- The distance to the copied word is `int(expovariate(1/60))` words before the last one, clamped.
- No hash seed is recorded. The word-order measure depends on set order.

## Hash seeds

hashseeds.csv, seeds 0 to 4. The word-order measure ranges from 0.1427 to 0.1449 (seeds 21 and 23)
and 0.1379 to 0.1388 (seed 22). Miss counts, best trial, bars and call are the same in all five.

## What ran

Python 3.14.7, standard library, one process at nice -n 10. S79 loader and ZL file from the research
archive (the ZL file is identical to dl/ivtff/ZL3b-n.txt). About 11 s per trial, 7 minutes per run.

    env PYTHONHASHSEED=K nice -n 10 python3.14 -B -s scripts/t1555_scribe.py OUT.json MODE
    python3.14 -B scripts/t1555_checks.py OUT.json CHECKS.csv

| Run | Mode | K | Exit |
|---|---|---|---:|
| judged, run.json | code | 0 | 0 |
| repeat | code | 0 | 0 |
| distinct-pair weights, pairs_run.json | pairs | 0 | 0 |
| hash spread | code | 1, 2, 3, 4 | 0 |

The two code runs at K = 0 are byte-identical in JSON and log (cmp). The first-pass output is from the
script as of ddd42be8. Its further repeats were stopped once the K = 0 output was complete.

No forbidden script or other recount's files were opened before the first pass was pushed. The shared
modules bring in scripts/vx.py, t253_pages.py, t255_e_habit.py and their imports. Those were read in
part to see what the shared row function computes. The shared loaders read four command-line values at
import, so the script supplies them.

## Text slips

- results/t290.md:1 and tasks.csv:291: the weights are per linking position, not per distinct pair.
- findings.csv:294 (F293): "now also line-start and line-end marking". Line-end marking was already
  among T287's test misses (results/t287.md:91). Only line-start is new.
- results/t290.md: no command, search rule or shuffle count is stated.

T290 ran no control of its own, so there was no control outcome to reproduce.
