# T617 plan: how much may the spelling vary and still share words across a sheet?

Issue #233. Written and committed before any T617 text was made or scored.

## Hypothesis (the scribe's process)

The scribe has a chapter open and fills both leaves of a loose sheet from its first letter. He spells each unit with a
table picked by a chart glance or a card. With the same words on both leaves, the pair of T595 still gave partner
excess -3.77 against the Voynich's -12.12 (T609 (d)). If fewer tables (k) or a more obedient chart (q) let a
homophonic scribe reach -7.72, spelling variety is the barrier. If none does, shared words must be repeated as
written.

## Fixed design

- **Arm.** T609 (d): each leaf of sheet n reads Latin chapter n from its first letter, and starts it again if it runs
  out. Writing order is T554's shuffled sheet stack, `V.plan("sheet", L, seed)`.
- **Scribe.** T581's B scribe as T595 uses it (x .5, p_h .025), imported unchanged. **B only**: only section B is
  varied, and the decision is made on section B's sheets (`partner_B` of `sheet_stats`). The values of B's sheets do
  not depend on section A's text (distances and distance curves are kept per section).
- **Grid.** k in {3, 4, 6} x q in {.5, .7, .9}. T595's own setting is k 4, q .7.
  - k is the number of tables on the desk: `T.desk(TABLES)` at `scripts/t579_tables_lift_cap.py:109`, with
    `TABLES = 4` from `scripts/t572_tables_lift.py:13`, carried out by `desk(k)` at `scripts/t565_fewer_tables.py:47`.
    It is set by assigning `t579_tables_lift_cap.TABLES`. k 1 and 2 cannot generate (T607).
  - q is the chart share: `Q = {"A": .5, "B": .7}` at `scripts/t489_fusion.py:12`, read by the writer at line 52 and
    by the reader at `scripts/t546_final_pen_lift.py:133`. It is set by assigning `t489_fusion.Q["B"]`.
- **Poured Latin (positive control).** The words of the same chapter, cleaned word by word with `clean_line`, are
  written as plain words into the same pages with `scorecard.wrap_into` (the pour of T373 and T461), each leaf from the
  chapter's first word, width scaled by mean word length. No cipher.
- **Seeds** 1050-1054.

## Controls, run first

1. Poured Latin gives partner excess <= -7.72 on section B on at least 4 of 5 seeds. If not, stop: the measure cannot
   show sharing from identical text.
2. T609 (d) at T595's settings, A plus B pooled as T609 scored it: the median of the five new seeds lies inside the
   range of T609's five seeds, -4.09 to -2.42. If not, stop.
3. Reader at least 98.5% on every enciphered text. Any lower text: control-failed.
4. `pair()`'s own wrapper control: the reference B seed 910 text is reproduced byte for byte in every cell's process.

## Decision rule (issue #233)

- **favored** (spelling variability is the barrier): the median partner excess falls (grows more negative) strictly
  from k 6 to 4 to 3 at every q, and some cell reaches <= -7.72 on at least 3 of 5 seeds.
- **refuted** (no homophonic scribe can): no cell has a median below -5.12.
- **undecided**: otherwise.

A cell the scribe cannot write is reported as undecodable and reaches nothing.

## Reported per cell

Partner excess and nesting slope per seed, medians, seeds inside -16.59 to -7.72, types per 10k, singletons, edge
excess, and the share of plaintext word tokens on a leaf whose cipher spelling (the glyphs of all cipher units that
overlap the word) also occurs on the partner leaf, beside the same share for every pair of B leaves on different
sheets. The Voynich's own section B value and interval are shown beside the pooled interval the rule uses. The pooled
value of each cell with section A at T595's settings is shown too; it decides nothing.

## Abstaining

A failed control gives no verdict. Anything chosen after seeing numbers is labeled exploratory.
