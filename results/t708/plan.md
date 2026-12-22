# T708 plan: do words straight above each other pair like line openers?

Written and committed before any rho, interval, seven-pair count or verdict. Computed so far:
the fixture, and `eligible.json` (expected counts, the opener MI of T658's openers, and the
mid-line MI, none of which is a rho or a seven-pair count).

## Question

T658's seven opening pairs tie a line's first glyph to the first glyph of the line above. T702
found they are not in-line word pairs. Do mid-line words straight above each other carry the same
directed pairs (a general glance up while choosing any word), or do only openers carry them?

## Tables

| Table | Observed | Expectation |
|---|---|---|
| Opener | adjacent first glyphs of lines, T658's loader through T702's `prep` and `vertical`, 89 eligible directed pairs | T658's exact expectation (first, second, last lines fixed, middle lines exchangeable) |
| Mid-line | T358's d = 0 pairs: a non-first word and the word straight above its start, no-gap lines of one paragraph (`t328_gap_junction.lines`, `t357_null_audit.collect`, key `d0`); first glyphs in T658's 12 classes | T358's null: the lower words are exchanged within strata (page, fifth of the line, parity class), no self-matches. Exact mean per pair is the sum over strata of n(upper = x) n(lower = y) / n |

The opener table and the mid-line table come from two parsers (T644 and T358). Both are used
unchanged.

## Eligibility

A pair is eligible if its expected count on ZL3b is at least 5 (T658's floor). The opener list is
T658's 89 pairs (the script checks it against T658's `plan.md`). The mid-line list is every
off-diagonal pair with expected count at least 5 in ZL3b. Rho uses the pairs in both (ZL3b: opener
89, mid-line 111, shared 84). The sets are fixed on ZL3b and reused for IT2a. Same-glyph pairs
are left out of the primary rho (T658's table has none). Beside: they are kept, using the 8
same-glyph pairs eligible in both tables.

## Statistics

1. Spearman rho (average ranks) between log O/E of the opener table and log O/E of the mid-line
   table over the shared pairs, with a 2,000-draw page bootstrap (pages resampled with
   replacement, both tables recomputed from the same draw, percentile interval 2.5 to 97.5,
   `numpy.random.default_rng(708)`). Draws with a zero expectation are dropped.
2. The mid-line total of the seven pairs (y>o, y>d, o>q, d>q, s>q, q>ch, q>sh), with p from 10,000
   exchanges of T358's shuffle, `Random(708)`, upper tail (1 + #null >= observed) / 10,001. The
   simulated mean must match the exact total within four standard errors.

## Controls, run first (ZL3b, 20 trials each)

(a) Synthetic mid-line lower words. Keep T358's strata and upper words. Draw each lower class from
the upper class with weight (marginal of mid-line lower classes) times (opener O/E, each count
plus .5) raised to s. s is fitted (bisection on 0 to 8, 14 steps, mean of 3 draws) so the
synthetic pairs' MI equals the opening MI of T658's openers (0.1098 nats). Pass: rho's interval
lower bound above .3 in at least 16 of 20.

(b) Words shuffled within each line (every word of every line), then T358's pairs rebuilt on the
shuffled text. Pass: rho's interval includes 0 in at least 18 of 20.

(c) Plant at ratio 1.37. A fresh exchange of the real pairs has lower classes swapped within
strata until the seven-pair total equals round(1.37 x exact expectation). Pass: detected at
p < .05 against the exchange null in at least 16 of 20 (20 unplanted exchanges give the false
positives).

If any control fails, the manuscript scores are withheld and the result is control-failed. `score`
refuses to run until all three pass.

## Verdict (ZL3b, primary)

| Verdict | Rule |
|---|---|
| general glance | rho's interval lower bound above .3 and the seven-pair total has p < .05 |
| opener habit | rho's interval includes 0 and the seven-pair total has p > .2 |
| mixed | anything else |

IT2a is scored the same way beside and does not change the ZL3b verdict.

## Beside (descriptive)

Same-glyph pairs left out and kept; Currier A and B apart (pages by `$L`; rho over shared pairs
with expected at least 5 in the subset in both tables; seven-pair total with its own exchange
null); every pair's opener and mid-line log O/E.

## Fixture

T658's and T702's fixtures; mid-line rows from a toy set of lines; per-page O and E against
enumeration of every order of the lower classes; MI of a known table (ln 2); the plant (target
reached, upper classes and stratum inventories kept); same-glyph pairs absent from T658's pair
list. `--mutate=pagesum` (pools pages in the aggregation) and `--mutate=xplant` (target off by
one) both fail it.

## Run

`scripts/t708_run.sh controls`, then `score`, then `report`. Up to 4 processes at nice 10.
