# T758: does word length or the change of strata lower the lexical doubt odds?

[Issue 361](https://github.com/nmoinvaz/voynich-log/issues/361). Exploratory: T749's 4.59 and 6.50 and T756's 1.85 and 2.30 are seen. The odds of variant (a) are not.

## Data

T749's gaps and outcome, through T753's `inputs` and `material`. Readings are ZL3b-n and GC2a-n. A gap is exposed when its joined spelling occurs at least 5 times on other pages and reference when it occurs never. Counts 1 to 4 are omitted.

## Variants

Strata are section (ZL's A, B or Other, as in T756) by T745 glyph pair.

| Variant | Length bins | Word list | T753 name |
|---|---|---|---|
| (a) | none | own reading | - |
| (b) | joined form and shorter piece | own reading | Length |
| (c) | joined form and shorter piece | IT2a | Combined |

All three variants score the same gaps within a reading under one word list; (c) changes the list.

## Estimator

T756's: Mantel-Haenszel odds over the pooled strata, rebuilt inside each of 2,000 whole-page draws, Random(758), 2.5% and 97.5% percentiles.

## Order

1. Reproduce T756's length gate and estimates with its own code and seeds.
2. Check (a)'s page-by-pair margins equal T749's and (b)'s equal T753's.
3. Gate all three, commit, then score.

## Gate

T756's plant at odds 1.5, 20 copies per reading, Random(1756) restarted per variant and run ZL then GC, so (b)'s copies are T756's. A variant passes if each reading's lower bound is above 1 in at least 16 copies.

## Decision

The issue's two conditions can both hold: (a)'s lower bound can lie above (b)'s point while the two intervals overlap. They are read in this order, confirmed by the coordinator before any new odds.

1. Untestable if (a) or (b) fails its gate.
2. Length explains part if (a)'s lower bound is above (b)'s point in both readings.
3. Otherwise, strata explain the drop if the (a) and (b) intervals overlap in both readings.
4. Otherwise mixed.

A variant that fails its gate is not scored. (c) is reported beside and cannot change the call.

## Share

Per reading, the share of the drop credited to length is (log a − log b) / (log T749 − log b), with T749's page-stratified odds (4.59 ZL, 6.50 GC2a). It is a point value and carries no interval.
