# T487 plan: the sheet of word parts is revised at each new quire

Fixed before any scoring. Only page counts per quire were looked at.

## Hypothesis (the scribe's process)

The scribe composes as in T467: a sheet of prefix, core and suffix columns (200 rows each), a small chart, and three
fingers. When he starts a new quire he revises the sheet: he scrapes out some rows and writes in other word parts of the
same stock. Pages of one quire then share vocabulary, and later sheets drift from earlier ones.

## Design

- T467's chosen setting: j = 0.5, s = 0.4, move = jump. The chart is T467's, fitted per section: the same set of suiting
  prefix heads after each glyph. The suiting rows are recomputed from the sheet in use. The chart question is T486's.
- Unit of revision: the quire (`$Q`, through `t459_hands.page_info()`), not the bifolio. A sheet serves every page of that
  quire in the section's layout pour (A: 11 sheets over 114 pages; B: 9 over 82). The fingers stay where they are.
- First sheet: T455's sheet of the section.
- Redraw rule: at each quire boundary, in each of the three columns, round(200 r) rows picked at random without
  replacement are overwritten. Each takes the part (of that column) of one word token drawn uniformly, with replacement,
  from the section's words. Revisions accumulate from quire to quire.
- The revisions use their own random generator (one history per seed), so the fingers' draws are T467's.
- Grid: r in {0.05, 0.1, 0.2, 0.4, 0.7, 1.0}. r = 0 is a control, not a candidate. Seeds 455-459.

## Controls (run and reported first)

1. Harness: Timm misses 7 traits in layout A and 4 in B.
2. r = 0 reproduces T467: the same misses per seed on A (3 3 3 4 3) and B (4 4 4 4 4), and all texts byte-identical to
   `results/t467/`.
3. Legality: every word splits into a prefix, core and suffix of the sheet in use when it was written.
4. The mechanism can make drift (generator text only, A layout): at r = 1.0 every seed's drift rho is above every
   r = 0 seed's, with p < 0.01.

Any failure: control-failed, nothing further is scored.

## Choice and scoring

Drift "matches" in a layout when the trait matches (`scorecard.match`: rho >= 0.1 and p < 0.01, as for the Voynich) in at
least 3 of the 5 seeds. Misses are T448's 12 traits (seed 448), median over 5 seeds.

r is chosen on A: among the r whose drift matches, lowest median misses, then lowest mean, then lowest mean distance in
bands. If none matches, the r with the highest median rho is taken, for description only. B's sheets and chart are built
from B's words and scored with the chosen r, no retuning.

## Decision rule (from the issue)

- favored if drift matches in both A and B, and median misses are at most 3 on A and at most 4 on B (T467's);
- refuted if no r matches drift in A;
- otherwise undecided.

## Descriptive only

`gates.py` edge excess, singleton share and h2 at equal token counts (seed 455), beside the Voynich and r = 0.
