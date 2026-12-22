# T510 plan: a chart from suffix part to core part, used only after a written prefix

Written before any scoring. Sheet, walk, junction chart, line rule and measures are T501's.

## Hypothesis

The scribe links whole words by the ending he just wrote. Beside the sheet lies a short chart: each ending names one
core. When the next word opens with a prefix, he may put his core finger on the named core. When it starts at its core,
he does not, so the junction chart alone governs the junction.

## The process

- T501's chosen setting: three independent fingers, s = .05, junction chart r4, j_A .15, j_B .35, jump.
- **Core chart.** One entry per non-empty suffix part on either sheet. Its core part is the one on a uniform random row of
  sheet A's core column, drawn with `random.Random("t510-" + ending)` (ending = its glyphs joined by "."). A core that
  fills many rows is named by more endings, so core frequencies stay near the sheet's. The draw reads the part lists and
  their row counts only, never a word pair. It is not changed after scoring.
- On sheet B the same chart is used. An entry whose core is not on sheet B is not followed. No entry for "no ending".
- Before each word, after the fingers have moved and after the junction chart has set the prefix: if the last word's
  suffix part has an entry and the prefix finger is on a non-empty part, then with probability k the core finger goes
  to the first row of the named core. His own draw stream, so k = 0 changes nothing else.
- Fresh at each line: not at a paragraph's first word; a word pushed to a new line gets a random core row if the chart
  had placed it.

## Grid

k = 0 (T501, the control), .25, .5, .75, 1.

## Controls (run and reported first)

1. k = 0 reproduces T501's ten committed texts (A and B, seeds 455-459) byte for byte.
2. Legality: every word of every run splits into a prefix, core and suffix on its sheet.

Any failure: control-failed, nothing further is scored or saved.

## Decision rule (from the issue)

"Within 25%" is |x - V| / V <= .25 on the median of seeds 455-459, for:

| Measure | Source | Voynich A | Voynich B |
|---|---|---:|---:|
| Word-pair MI excess | T448 `wordmi` | +.060 | +.082 |
| Near-repeat excess | T448 `near` | +24.9% | +29.4% |
| Edge excess | `gates.edge_excess`, as in T500 and T501 | +.138 | +.250 |

Misses are the median T448 miss count out of 12.

- **Choice on A:** among the k with word-pair MI and edge excess both within 25%, word-pair MI closest to Voynich, then
  fewest misses.
- **Refuted:** no k has both of those within 25% on A.
- **Favored:** at the chosen k, word-pair MI, near-repeats and edge excess are within 25% in A and in B, and misses are
  at most 2 on A and 4 on B.
- **Otherwise undecided.**

If refuted, the k with word-pair MI closest on A is still run on B, saved and reported, outside the rule. B is run for
the chosen k only (and k = 0 as the control). It is not untouched: T501 scored B at k = 0.

## Abstaining

A control failure gives no verdict on the manuscript.

## Reported, not part of the rule

The `gates.py` gates (singletons, h2, line reset) and the T448 traits. Anything added after seeing results is
exploratory.
