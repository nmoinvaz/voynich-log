# T501 plan: a finger that does not linger on one row

Written before any scoring. Sheet, walk, chart, line rule and measures are T455's, T467's and T500's.

## How the walk works now (read from `t467_walk_junction.compose`)

- Three fingers, one per column. Before each word, **each finger on its own** stays with probability s = .2, else jumps
  to a uniformly random row of its column.
- Parts fill the rows by frequency, copies on consecutive rows. A jump to another row can show the same part.
- With probability j the prefix finger then goes to a row the chart allows after the last glyph.

So the issue's first rule, columns moving independently, is what the walk already does. It cannot change anything
except through s.

## Which mechanism makes the one-edit neighbors

`near` counts words that equal, or are one glyph from, one of the three words before them on the line, against
within-page shuffles. Existing data (T455, no chart, jump): s = 0 gives +1% to +6%, s = .2 gives +118%, s = .4
gives +252%. The excess is the stay. Independent stays often keep two of the three parts at once (about one word in
ten at s = .2), and the third part is then often the same or one glyph off. The fix to try is fewer kept parts, not
independence. s below .2 was never tried with the chart.

## The scribe's process: two finger rules

- **indep** (T500's rule): each finger on its own stays on its row with probability s, else jumps.
- **skip**: a finger that would stay slips down one row instead (it never rereads the row). Copies sit on consecutive
  rows, so it mostly shows the same part; it is expected to change little.

## Grid (6 settings)

indep s = .2 (T500), .1, .05, 0; skip s = .2, .1. Chart r4, j_A .15, j_B .35, jump: all T500's. j_B is not refitted.

## Controls (run and reported first)

1. indep s = .2 reproduces T500's ten committed texts (A and B, seeds 455-459) byte for byte.
2. Legality: every word of every run splits into a prefix, core and suffix on its sheet.

Any failure: control-failed, nothing further is scored or saved.

## Decision rule (from the issue)

"Within 25%" is |x - V| / V <= .25, on the median of seeds 455-459: near-repeat excess (Voynich A +24.9%, B +29.4%)
and edge MI excess (`gates.edge_excess`, as in T500). Misses are the median T448 miss count out of 12.

- **Refuted:** no setting has both near-repeats and edge excess within 25% on A.
- **Choice on A** (otherwise): among the settings with both within 25%, fewest misses, then near-repeats closest.
- **Favored:** the chosen setting has near-repeats within 25% in A and in B, and misses at most 2 on A and 5 on B.
- **Otherwise undecided.**

If refuted, the setting with near-repeats closest on A is still run on B, saved and reported, outside the rule.
B is run for the chosen setting only. It is not untouched: T500 scored B's traits at indep s = .2.

## Reported, not part of the rule

`gates.py` singletons, h2 and line reset (T461's pass marks). Anything added after seeing results is exploratory.
