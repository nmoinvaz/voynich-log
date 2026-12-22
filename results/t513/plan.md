# T513 plan: the ending chart also acts on words that start at the core

Written before any scoring. Sheet, walk, junction chart, line rule, measures and the chart for prefixed words are T510's.

## Hypothesis

Most of A's words start at the core, so a whole-word link must act there too. The junction chart sets the first glyph and
the ending chart names the rest of the core.

## On the desk

- T501's sheet, three fingers, s = .05, junction chart r4 (ending glyph to prefix head), j_A .15, j_B .35, jump.
- T510's core chart (ending to core), used when the next word has a prefix. Unchanged.
- **A core-glyph column on the junction chart.** r4 names prefix heads only, and a prefix never holds a core glyph, so it
  cannot set the first glyph of a core. The column gives each last glyph g one core first glyph h(g): the first glyph of
  the core on a random non-empty row of sheet A's core column, `random.Random("t513-junction-" + g)`. Row-weighted, so
  glyph frequencies stay near the sheet's.
- **A second column on the ending chart.** Each ending e names one core starting with h(last glyph of e): the core on a
  random row among sheet A's core rows that start with that glyph, `random.Random("t513-" + e)` (glyphs joined by ".").
- Both are drawn from part lists and row counts only, never from a word pair, and are not changed after scoring.

## The process, per word

After the fingers have moved and the junction chart has (with probability j) set the prefix:

- if the last word's ending has an entry and the word is not a paragraph's first, then with probability k the scribe
  follows the chart, on the same draw stream as T510;
- prefix finger on a part: T510's core for that ending;
- prefix finger on "no part": the junction column's glyph, then the ending's core starting with it. This also covers a
  word whose core finger was on "no core": it gets the named core;
- a followed word pushed to a new line gets a random core row, as in T510.

The whole link on a prefix-less word (first glyph and core) is under k, so that k = 0 changes nothing.

**No core starts with the allowed glyph:** cannot happen on A, by construction. On sheet B the same chart is used; if the
named core is not on sheet B the entry is not followed and the word stands as the fingers left it (T510's rule).

## Grid and seeds

k = 0, .25, .5, .75, 1. A: seeds 455-459 (T501's and T510's). B held out: fresh seeds **5130-5134**.

## Controls (run and reported first; any failure: control-failed, nothing further scored)

1. k = 0 reproduces T501's ten committed texts (A and B, seeds 455-459) byte for byte. T510's k 0 passed the same test.
2. k = 1 with the prefix-less link switched off reproduces T510's ten committed k = 1 texts byte for byte.
3. Legality: every word of every run splits into a prefix, core and suffix on its sheet.

## Decision rule (from the issue)

"Within 25%" is |x - V| / V <= .25 on the median of 5 seeds. Misses are the median T448 miss count out of 12.

| Measure | Source | Voynich A | Voynich B |
|---|---|---:|---:|
| Word-pair MI excess | T448 `wordmi` | +.060 | +.082 |
| Near-repeat excess | T448 `near` | +24.9% | +29.4% |
| Edge excess | `gates.edge_excess` | +.138 | +.250 |

- **Choice on A:** the k with word-pair MI closest to the Voynich, then fewest misses.
- **Refuted:** no k has A's word-pair MI and edge excess both within 25%.
- **Favored:** at the chosen k, A's word-pair MI, edge excess and near-repeats are within 25%, and median misses are at
  most 2 on A and 3 on B.
- **Otherwise undecided.**

B at the chosen k decides. B at the other k is run after the choice, for the report only, and changes nothing. B's sheet is
not untouched: T501 and T510 scored it on seeds 455-459.

## Abstaining

A control failure gives no verdict on the manuscript.

## Reported, not part of the rule

`gates.py` gates (singletons, h2, line reset), T448 traits, share of words that followed the chart. Anything added after
seeing results is exploratory.
