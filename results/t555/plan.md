# T555 plan: a two-way chart, ending and first glyph to core

Written before any scoring. Sheet, walk, junction chart, line rule, measures and the chart for prefixed words are T510's and T513's.

## Hypothesis

T513's prefix-less link named one core glyph per last glyph (the junction column), which fixed a word's first glyph from the
word before and drove edge coupling to +.600 at k .5 (Voynich A +.138). A 15th-century scribe copying from a grid does not
need to do that. His fingers have already landed on a core row, and he keeps the first glyph he sees there. He then reads the
core off a two-way grid: the previous word's ending down one side, that first glyph across the top. The cell names the core.
The first glyph is never changed, so the chart cannot add edge coupling. The core after the first glyph depends on the
ending, which is word-to-word information.

## What would favor it over the strongest alternative

The strongest alternative is T513's one-way link, which reaches A's word-pair MI only by breaking the edge. The two-way chart
is favored if it reaches A's word-pair MI within 25% of Voynich A while edge excess also stays within 25%.
T510 (no prefix-less link) is the second alternative: it keeps the edge but misses the MI.

## What would refute it

No k on the grid has A's word-pair MI and edge excess both within 25% of Voynich A.

## What can be learned

Both outcomes are reachable. The chart cannot move the first glyph of a word, so edge excess stays near k 0's +.14 unless
the chart changes cores' weights enough to move glyph-to-glyph statistics. Word-pair MI can rise or stay flat. A flat MI
would show that a core named by (ending, first glyph) adds too little, which refutes.

## On the desk

- T501's sheet, three fingers, s = .05, junction chart r4 (ending glyph to prefix head), j_A .15, j_B .35, jump.
- Prefixed words (the prefix finger is on a part): T510's one-way ending-to-core chart, unchanged.
- Prefix-less words (the prefix finger is on no part): the new two-way chart.
- No junction column. The first glyph of a prefix-less word is whatever the core finger left.

## The two-way chart (fixed here, drawn off sheet A, never changed after scoring)

Entry (e, h) for each ending e on either sheet (a non-empty suffix part) and each first glyph h of a core on sheet A:
the core on row r drawn by `random.Random("t555-" + ".".join(e) + "|" + h).choice(rows)`, where `rows` are the rows r of sheet
A's core column whose core is non-empty and starts with glyph h. Glyphs are the sheet's parts' glyph tokens; endings are joined
by ".". Drawn from part lists and row counts only, never from a word pair. The chart is written to `chart.json` in this folder
by the script before scoring; it depends on nothing but the formula.

## The process, per word

After the fingers have moved and the junction chart has (with probability j) set the prefix:

- if the word is prefixed, the previous word has an ending entry in T510's chart and the word is not a paragraph's first,
  then with probability k the scribe takes the core named for that ending (T510, same draw stream);
- if the word is prefix-less and its core finger is on a core, h is that core's first glyph; if (previous ending, h) has an
  entry on this sheet and the word is not a paragraph's first, then with probability k the scribe takes the named core;
- a prefix-less word whose core finger is on "no core" is left as the fingers wrote it (no first glyph to look up);
- a followed word pushed to a new line gets a random core row, as in T510 and T513.

k = 0 draws nothing from the habit stream, so it changes nothing.

On sheet B the chart is the same. An entry whose core is not on sheet B is not followed and the word stands as the fingers
left it (T510's rule).

## Grid and seeds

k = 0, .25, .5, .75, 1. A: seeds 455-459 (T501's, T510's, T513's). B held out on fresh seeds **5550-5554**. Medians of five.

## Controls (run and reported first; any failure: control-failed, nothing further scored)

1. k = 0 reproduces T501's ten committed texts (A and B, seeds 455-459) byte for byte.
2. k = 1 with the prefix-less chart switched off reproduces T510's ten committed k = 1 texts byte for byte.
3. Legality: every word of every run splits into a prefix, core and suffix on its sheet.
4. Property of the chart: in every run, every followed prefix-less word keeps the first glyph its fingers landed on (the
   script counts words whose first glyph changed under the chart; must be 0).

## Decision rule (from the issue)

"Within 25%" is |x - V| / V <= .25 on the median of 5 seeds. Misses are the median T448 miss count out of 12.

| Measure | Source | Voynich A | Voynich B |
|---|---|---:|---:|
| Word-pair MI excess | T448 `wordmi` | +.060 | +.082 |
| Near-repeat excess | T448 `near` | +24.9% | +29.4% |
| Edge excess | `gates.edge_excess` | +.138 | +.250 |

- **Choice on A:** the k with word-pair MI closest to the Voynich, then fewest misses.
- **Refuted:** no k has A's word-pair MI and edge excess both within 25%.
- **Favored:** at the chosen k, A's word-pair MI, edge excess and near-repeats are within 25%, and median misses are at most 2
  on A and at most 3 on B.
- **Otherwise undecided.**

B at the chosen k decides the misses. B at the other k is run after the choice, for the report only. B's sheet is not
untouched: T501, T510 and T513 scored it on other seeds. B's word-pair MI, edge and near-repeats are reported against the
Voynich B values but are not part of the rule.

## Abstaining

A control failure gives no verdict on the manuscript.

## Comparison only (not in the rule)

T595's two-scribe model (F668), A seeds 980-984 and B seeds 980-984, read from `results/t595/t595.json`: word-pair MI, edge,
near-repeats, misses. T595 is a different scribe and different seeds, so it is not a control.

## Reported, not part of the rule

`gates.py` gates, T448 traits, share of words that followed the chart. Anything added after seeing results is exploratory.
