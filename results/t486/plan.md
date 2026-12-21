# T486 plan: the table walk with a junction chart drawn up in advance

Fixed before any scoring. Nothing was computed for this plan. Sheet, walk, line rule and measures are T455's and T467's,
imported.

## Hypothesis (the scribe's process)

On the desk lie the sheet of word parts and a small chart he drew up before writing: beside each glyph a word can end on,
the prefix rows to go to next. Before a word, with probability j, his prefix finger goes to one of those rows. Otherwise
it stays or moves as in T455. At a new line it goes to any row. The chart was decided in advance, not learned from any
text's junctions.

Favoring outcome: such a chart does about as well as T467's fitted one, including the coupling on A and B. Falsifying
outcome: no such chart gets A's coupling near Voynich A's. The strongest alternative is that T467's match came from
fitting the chart; the grid and a held-out B can deliver either.

## Charts

A chart gives each ending glyph one prefix head (the first glyph of a prefix part, or "empty"); the suiting rows are all
the sheet's prefix rows with that head. He picks one uniformly. Ending glyphs are those a word built from the sheet can
end on (last glyph of a suffix part, or of a core part where the suffix column has an empty row). Only the sheet's two
lists are used, never which glyph follows which.

- `abc` (structured): heads sorted, "empty" first, then by EVA letter; ending glyphs sorted by EVA letter. The k-th
  ending glyph takes the k-th head, starting over when the heads run out. EVA order stands in for whatever fixed order
  the scribe gave his signs.
- `r1` to `r5` (random): each ending glyph draws a head uniformly, Python seed "t486-<4861..4865>-<glyph>".

B's sheet is built from B's words and its chart by the same rule with the same seed. No retuning.

## Grid

chart (6) x j (0.25, 0.5, 1.0) x s (0.2, 0.4, 0.6) x move (jump, slide) = 108 settings, on A, seed 455.
Choice: fewest T448 traits missed; ties by the smallest |edge - V| / V. The chosen setting is then run with seeds
455-459 on A and on held-out B.

## Controls (run and reported first)

1. With T467's fitted chart and its chosen setting (j .5, s .4, jump), seeds 455-459: A and B misses and edge excess
   equal T467's, and the committed T467 texts are reproduced byte for byte.
2. Legality: every word written by any run splits into a prefix, core and suffix on the sheet.

Any failure: control-failed, nothing further is scored.

## Decision rule (from the issue)

"Edge MI excess" is `gates.edge_excess` within lines, at the Voynich layout's token count (the generated text has
exactly that many words). "Within 25%" is |E - V| / V <= 0.25.

- Favored: on the chosen setting, B's median misses over 5 seeds is at most 4, and the median edge excess is within 25%
  of Voynich in both A and B.
- Refuted: none of the 108 scan settings has A edge excess within 25% of Voynich A.
- Otherwise undecided. A control failure abstains.

## Descriptive only

For the chosen setting (seed 455): `gates.py` edge excess, singleton share and h2 at equal tokens. Near-repeat excess.
How many scan settings per chart fall within 25% on edge excess. Anything added after seeing results is labeled
exploratory.

## Exploratory, added after the verdict (cannot change it)

Every one of the 108 scan settings overshot A's edge excess (lowest +0.216 against +0.138), so the refutation line was
met from above: the one-head chart couples too strongly even at j = 0.25. The arm repeats the scan with
j in {0.05, 0.1, 0.15}, everything else unchanged (same charts, s, moves, choice rule; five seeds on A and B).
It is post hoc, and B has been seen once at another setting.
