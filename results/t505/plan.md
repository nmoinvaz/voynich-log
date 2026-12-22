# T505 plan: a second chart from the last suffix row to the next core row

Written before any scoring. Sheet, walk, prefix chart, line rule and measures are T501's.

## Hypothesis

The scribe links whole words, not only the junction. Beside the sheet lies a second chart, drawn up in advance: for each
suffix row it names a core row. Writing a word, he sometimes looks up the row his suffix finger is on and puts his core
finger on the row named there. This gives word-pair information without keeping a row, so without near-repeats.

## The process

- T501's chosen setting: three independent fingers, s = .05, prefix chart r4, j_A .15, j_B .35, jump.
- **Second chart:** 200 entries, suffix row -> core row, each a uniform random core row from `random.Random("t505-chart-5050")`.
  One chart for both sections and all seeds. No text is read to make it. It is not changed after scoring.
- Before each word, after the fingers have moved, with probability k the core finger goes to the row the chart names for
  the suffix row of the last word written. His own draw stream, so k = 0 changes nothing else.
- Fresh at each line: not at a paragraph's first word; a word pushed to a new line gets a random core row if the chart
  had placed it.

The chart works on rows. A frequent suffix fills many rows, each naming its own core row, so the link seen in the text is
weaker than the habit. That is a property of this chart, and part of what is tested.

## Grid

k = 0 (T501, the control), .25, .5, .75, 1.

## Controls (run and reported first)

1. k = 0 reproduces T501's ten committed texts (A and B, seeds 455-459) byte for byte.
2. Legality: every word of every run splits into a prefix, core and suffix on its sheet.

Any failure: control-failed, nothing further is scored or saved.

## Decision rule (from the issue)

"Within 25%" is |x - V| / V <= .25 on the median of seeds 455-459: word-pair MI excess (T448 `wordmi`; Voynich A +.060,
B +.082) and near-repeat excess (A +24.9%, B +29.4%). Misses are the median T448 miss count out of 12.

- **Choice on A:** among the k with both within 25%, word-pair MI excess closest to Voynich, then fewest misses.
- **Refuted:** no k has both within 25% on A.
- **Favored:** the chosen k has both within 25% in A and in B, and misses at most 2 on A and 4 on B.
- **Otherwise undecided.**

If refuted, the k with word-pair MI closest on A is still run on B, saved and reported, outside the rule. B is run for
the chosen k only (and k = 0 as the control). It is not untouched: T501 scored B at k = 0.

## Abstaining

A control failure gives no verdict on the manuscript.

## Reported, not part of the rule

`gates.py` edge excess, singletons, h2 and line reset. Anything added after seeing results is exploratory.
