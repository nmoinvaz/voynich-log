# T932 (#535): do longer Voynich words have shorter inner syllables?

**control-failed.** The order-1 glyph chain was called natural-like in 19.3% of redraws, over the gate's 10%. The manuscript's b was not computed, in any variant, and the rows beside the verdict were not run.

Plan and rule: [plan.md](plan.md).

## Gate

| Row | Texts | Natural-like | Off-natural | Needed | Gate |
|---|---|---|---|---|---|
| Bibles | 38 | 72.0% | 1.3% | >= 65% and <= 5% | pass |
| Naibbe | 2 | 0.0% | 100.0% | off >= 95% | pass |
| Order-1 chain on Latin | 1 | 19.3% | 0.0% | natural <= 10% | fail |
| Order-2 chain on Latin | 1 | 7.7% | 0.3% | beside | |
| Order-3 chain on Latin | 1 | 36.0% | 0.0% | beside | |
| Timm | 20 | 27.2% | 47.8% | beside | |

## Why the gate failed (post hoc, controls only)

The gate judged the order-1 chain from one generated text. That text has b = -.014 (se .009).

Over 100 more order-1 texts ([posthoc.csv](posthoc.csv)) b is -.001 with sd .008, so the gate's text sits 1.6 sd low. Their mean natural-like rate is 4.2%, and 9 of the 100 would fail alone. The row was a draw of one text where it needed an average over several. The same holds for the order-2 and order-3 rows.

This does not change the verdict.

## What was read from the manuscript

Types by syllable count and the Sukhotin vowels ([counts.csv](counts.csv)). No syllable lengths.

| Reading | Units | Types | 3 | 4 | 5+ | Vowels |
|---|---|---|---|---|---|---|
| ZL3b | eva | 6,868 | 1,877 | 287 | 13 | a c e h n o u y |
| ZL3b | runs | 6,868 | 2,166 | 415 | 26 | a c ch eee eeee g h n o sh u y |
| IT2a | eva | 6,947 | 1,931 | 276 | 10 | a c e h n o y |
| IT2a | runs | 6,947 | 1,931 | 276 | 10 | a c e ee eee eeee h n o y |

The vowels are not stable across the variants: ZL3b with runs as units makes `ch` and `sh` vowels, and the other three do not. A redesign should expect the four variants to define different syllables.

## Changes against the pilot, fixed before the first commit

- The second Naibbe stretch has 20,886 words, not 23,039: the text ends there. The pilot cut it the same way without saying so.
- The runs units join runs of `e` and `i` only. The pilot's runs counts also joined benched gallows.

## Run

```
t932_run.py DL REPO results/t932 gate
t932_run.py DL REPO results/t932 score     # writes control-failed, exits 1
t932_posthoc.py DL results/t932
```

`uv run --no-project --with numpy`, one process at nice -n 10, one BLAS thread. The gate and post hoc CSVs are byte-identical on a rerun with `python -I`.
