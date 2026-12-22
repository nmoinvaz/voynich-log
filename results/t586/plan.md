# T586 plan: what ties a line's opening to the line above?

Issue #202. Written before any T586 scoring. Voynich only, ZL3b, sections A and B (languages), running-text lines.

## Process (the scribe's hand)

A 15th-century scribe finishes a line, lifts the pen, and returns to the left margin. Before the first stroke he
may glance at the opening glyph above. T549 (F656) showed the glance habit, as a ban on repeating the opening
above, does not reproduce the Voynich tie (opening MI z 15.3 in A, 11.6 in B; same-opening O/E .48 / .77).
Three ways the tie can arise:

1. **Repeat avoidance only.** The tie is the empty diagonal of the pair table. Off the diagonal, openings are
   independent of the opening above.
2. **A few habitual pairs.** A handful of above-below pairs (alternating gallows, `q` then `o`, a fixed sequence of
   openers) carry most of the tie.
3. **A diffuse preference.** Every above glyph has its own mix of below glyphs, and no ten cells hold most of it.

## Data and units

- Lines: ZL3b-n `P` loci via `t130_133.zl_lines`, paragraphs and sections via `t325_oddity_screen.build` (imported
  unchanged). Lines in languages A and B only; a line must hold at least one word.
- Pair: two consecutive running-text lines on the same page. Above line i, below line i+1. This includes pairs that
  cross a paragraph start, which T325's paragraph pairs leave out.
- Opening = first glyph of the first word (`vx.glyphs`, so `ch`, `sh`, `cth` are one glyph). Closing = last glyph of
  the last word.
- Gallows-initial: opening glyph in `k t p f ckh cth cph cfh`.
- Paragraph position of a line: 0 for the first line of its paragraph (paragraph-start marker, or first line on its
  page), 1 or more after.

## Null (fixed)

Line order shuffled within each page, all lines of the page, 2,000 draws, `numpy.random.default_rng(586)`. Pairs are
the adjacent lines of the shuffled order. Each line carries its own attributes (first and last glyph, paragraph
position, gallows flag, section) to its new place, so every subset below is cut by the same rule in data and null.
Subsets are cut by the attributes of the lines in the pair, never by the original neighbor relation.

## Measures (all per language)

For each subset: pair count N, plug-in MI (bits) of above x below, null mean and sd, MI z. Same-glyph count O/E and z.

| Measure | Definition |
|---|---|
| Pair table | all cells (x above, y below): O, E (null mean), O/E, z = (O-E)/sd. Listed in the report: cells with E >= 5 and \|z\| >= 4 |
| Cell share of MI | MI = sum of cell terms p log2(p/(pa pb)); a cell's excess = its term in the data minus its mean term in the null. Top ten cells by positive excess, each as a share of total excess (MI minus null mean MI) and their cumulative share. Also the diagonal's (same-glyph) share |
| Concentration | sum of the ten largest \|excess\| over the sum of all \|excess\|; data against 200 fresh shuffled datasets treated the same way |
| Same-glyph removed | pairs with x = y dropped from data and from every null draw; MI z |
| Paragraph reach | (a) below line is not a paragraph's first (inside a paragraph), (b) below line is a paragraph's first (across a start). Also above = paragraph line 1, below later (line 1 -> 2), and above and below both later (later -> later). Each with and without same-glyph pairs. Power check for (b): (a) subsampled to (b)'s N, 200 draws, median z |
| Gallows | pairs where neither line is gallows-initial; MI z. 2x2 gallows / not gallows, O/E and z. Same-gallows vs other-gallows within gallows pairs |
| Fixed successor | top-successor share = sum over x of the largest cell in row x, over N; data against null z |
| Line end | all of the above, with the above line's last glyph in place of its first glyph (last glyph against next first) |
| Sections | per (language, section): O/E and z of every cell among the 10 commonest opening glyphs (A+B pooled), for the SVG |

## Controls, run first, output kept even if failed

1. **Shuffle calibration.** 200 fresh within-page shuffles (seed 5860), each scored against the 2,000-draw null. Rule as
   fixed: MI z in [-2, 2] on at least 190 of 200, for the primary measures (opening MI and closing-to-opening MI, A
   and B, all pairs). A correct null has about a 38% chance of 189 or fewer by binomial noise at 200 draws, and plug-in
   MI is skewed, so a second reading is fixed now: 2,000 further fresh shuffles (seed 5861), pass if at least 94%
   fall in [-2, 2]. Pass = the 200-draw rule or the 2,000-draw reading. Both counts are printed. Any other subset that
   misses is reported and flagged, and its z is not interpreted.
2. **Reproduction of F325 and STRUCTURE.md.** `t325.screen` on the unchanged `t327` pairings (seed 7 / 1007, +13), with
   the full pairing list: line start -> next line start F,F MI z 15.3 / 11.6 and same-glyph O/E .48 / .77;
   L->F z -1.3 / 0.8; L->L z .5 / 7.9; start two lines down same-glyph O/E 1.20 / 1.21; same word adjacent
   O/E .94 / .89, each at logged precision. Pair counts of the within-paragraph subset in this script must equal
   the screen's counts (same-glyph O equal).
3. **Planted few-pair habit.** In each language, within-page shuffled lines plus five habitual pairs
   (d->q, q->sh, s->ch, o->p, t->y; each time the above line opens with the first glyph, with chance .4 a later line
   of the page opening with the second is swapped in below). Found if all five planted cells are in the top ten
   by excess, their cumulative share is >= .5, MI z >= 4, and concentration exceeds the 95th percentile of the 200
   shuffled controls.

If control 1, 2 or 3 fails, the report says so and the Voynich table is not scored.

## Readings fixed before running (descriptive; no verdict is claimed beyond these)

| Reading | Rule |
|---|---|
| Repeat avoidance only | with same-glyph pairs removed, opening MI z < 3 in both A and B |
| A few habitual pairs | with same-glyph pairs removed MI z >= 4 in both, top-ten share of excess >= .5 in both, and concentration above the control's 95th percentile in both |
| Diffuse preference | same-glyph-removed MI z >= 4 in both, top-ten share < .5 in at least one |
| Within paragraphs only | across-start MI z < 2 while inside z >= 4, and the power check's median z >= 4 |
| Also across starts | both z >= 4 |
| Alternating gallows | gallows -> gallows O/E <= .8 with z <= -4 in both |
| Fixed sequence of openers | top-successor share z >= 4 in both, with same-glyph pairs removed too |
| Anything else | undecided |

Anything computed beyond this table is labeled exploratory in the report. The coordinator's extra requests (opening by
paragraph position, gallows-initial lines removed, per-section heat map) are in the table above.

## Output

`results/t586/`: `plan.md`, `controls.md`, `controls.json`, `t586.json`, `t586.md`, pair tables `pairs_A.csv` and
`pairs_B.csv` (opening) and `ends_A.csv`, `ends_B.csv` (closing -> opening), `t586.svg`.
Scripts: `scripts/t586_openings.py` (controls and run), `scripts/t586_graph.py`.
