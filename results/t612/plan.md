# T612 plan: does he alternate his line openers?

Written before any T612 scoring. Voynich only, descriptive. Depends on T586 (F685) and T549 (F656).
Loader, languages and units are T586's, imported unchanged (`scripts/t586_openings.py`, class `D`): ZL3b, languages A and B,
running-text lines, opening = first glyph of the first word, a line's paragraph position `pos` (0 for the first line of a
paragraph or of a page). T586's own pair counts are checked first (A 1443, B 2384 adjacent same-page pairs).

## Process (the scribe's hand)

A 15th-century scribe lifts the pen at the end of a line and returns to the left margin. T586 found his first stroke
steered by the opening above: the same glyph is avoided (same-glyph O/E .39 A, .58 B) and some directed pairs are
favored (o>q, q>ch, d>q). F325's screen found the opening two lines up repeated more than chance (O/E 1.20, 1.21).
Two ways to get that:

1. **One-line tie suffices.** He looks only at the line just above and avoids its opening. Avoiding the opening of line
   i makes line i+1 differ from i, so line i+2 has more room to match line i. A first-order chain produces lag-2
   repeats with no glance at line i.
2. **Alternation.** He keeps two openers going (ABAB), or cycles a short sequence (ABCABC), looking two or three lines
   up. Line i+2 repeats line i beyond what the one-line tie gives.

## What favors, what refutes

| Outcome | Reading |
|---|---|
| Favors alternation | lag-2 same-glyph O/E above the first-order chain's 95th percentile in both A and B |
| Refutes it ("one-line tie suffices") | lag-2 same-glyph O/E at or below the chain's 95th percentile in both A and B |
| Mixed | one language above, one not |
| Control-failed | any required control below fails; the Voynich is then not scored |
| Undecided | mixed, or the supplementary calibration (below) fails |

The evidence can deliver both outcomes: the chain null is the strongest alternative (the one-line tie, fitted to the
same pair table), and a planted alternation tests that the comparison can see it.

## Data and units

- Dataset per language: lines in file order (grouped by page), with page, paragraph position `pos`, illustration
  section (`hdr I`: A has H, P, S, T; B has H, T, B, C, S) and first glyph `fg`.
- Lag-k pair: line slots (i, i+k) inside one paragraph, i.e. `pos[i+k] >= k` (all k lines are in the same paragraph on
  one page). "Inside paragraphs" is the primary subset at every lag. Lag 1 over all same-page pairs (including those
  across a paragraph start) is also computed, for the control against F685.
- Statistic: same-glyph O/E at lag k = pairs with equal opening / expected pairs with equal opening.

## Shuffle null (fixed)

Opening glyphs permuted among the line slots of each page (the slot structure, `pos` and the pair set stay fixed), 2,000
draws, `numpy.random.default_rng(612)`. This is the line order shuffled within the page. The expected same-glyph count
is exact: per page with n lines, c_g lines opening with g and m valid slot pairs,
E = m * sum_g c_g (c_g - 1) / (n (n - 1)). The 2,000-draw mean is checked against it. The shuffle band in the graph is
the 2.5th to 97.5th percentile of the 2,000 O/E values.

## Chain null (second-order test; fixed)

For each language and illustration section, a first-order Markov chain over opening glyphs fitted by counts to that
section's inside-paragraph lag-1 pairs (previous opening -> opening, `pos[b] > 0`), plain counts, no smoothing. A
previous glyph never seen with a successor falls back to the section's marginal over non-first lines. Sections with fewer
than 150 inside-paragraph pairs are pooled into one "rest" section of their language.

Regenerated per page, with the real page layout kept (same lines per page, same `pos`):

- **First line of a paragraph, including the first line of every page** (`pos` 0): drawn independently from the section's
  distribution of paragraph-first openings. T586 found no opening tie across a paragraph start (MI z 0.8 A, 1.0 B), and
  the chain must not carry one.
- **Later lines** (`pos` > 0): drawn from the chain row of the opening of the line above.

1,000 draws (`default_rng(612)`), each scored like the data: same-glyph O/E at lags 1-4 inside paragraphs, with E exact
for the draw's own page composition. The decision uses the one-sided 95th percentile. A band in the graph is the
2.5th to 97.5th percentile. Pooled over sections inside a language. The chain is fitted to the observed pairs and used
as a parametric null; fit uncertainty is not propagated (the controls below show the false-alarm rate when the chain is
refitted to chain data).

Lags 3 and 4 get the same comparison. They are exploratory (the rule fixes only lag 2).

## Directed cycles (descriptive)

Lag-1 inside-paragraph table, cell E exact from the page compositions. Top cells: the 20 cells with E >= 5 and x != y
ranked by (O - E)/sqrt(E). Edges x->y are those cells. Strongest 2-cycle x->y->x and 3-cycle x->y->z->x among edges:
largest geometric mean of the edges' O/E. If a length has no cycle among the 20, the rule widens to all cells with
E >= 5 and O/E >= 1.3 (exploratory, labeled). The cycle is then tested beyond the chain: the count of lines windows that go
round it (2-cycle: triples x,y,x or y,x,y; 3-cycle: four-line windows x,y,z,x and rotations, all inside one paragraph)
against the chain draws' 95th percentile (cycle fixed from the data, not reselected per draw).

## Controls (run first; output kept even if failed)

Required:

1. **F685 reproduction.** Lag-1 same-glyph O/E over all adjacent same-page pairs equals .39 A, .58 B at two decimals.
   T586's pair counts (1443, 2384) reproduced. F325's lag-2 value (T325 screen on T327's pairings, seeds 7 / 1007,
   unchanged, run through `t586_openings.repro`) equals 1.20 A, 1.21 B. This script's lag-2 inside-paragraph value is
   reported beside it; a difference over .10 in either language is flagged (different null: page shuffle, not paragraph
   shuffle).
2. **Planted ABAB.** Per language, 20 datasets: openings permuted within each page (seeds 6120+), then on 10% of the
   pages (chosen at random, rounded) every line's opening is replaced by an alternation of two different glyphs drawn
   from the language's six commonest openers, random phase. The chain is fitted to that dataset itself and the test run
   as for the data. Found when lag-2 O/E exceeds the chain's 95th percentile. Pass: found in >= 18 of 20, in both
   languages.

Supplementary calibration (fixed now; a failure caps the verdict at "undecided"):

3. **No-alternation negatives.** Per language, (a) 20 within-page shuffles of the real openings and (b) 20 datasets
   generated from the Voynich-fitted chain, each refitted and tested as above. A dataset with lag-2 O/E above the
   chain's 95th percentile counts as a false alarm. Pass: at most 3 of 20 in each of the four cells (a rate of 5% gives
   4 or more of 20 about 1.6% of the time).
4. **Null calibration.** Shuffle-null mean against the exact E (within .5%).

If control 1 or 2 fails, the report says control-failed and the Voynich table is not scored.

## Output

`results/t612/`: `plan.md`, `controls.md`, `controls.json`, `t612_A.json`, `t612_B.json`, `t612.md`, `t612.svg`.
Scripts: `scripts/t612_alternation.py` (controls, run, report), `scripts/t612_graph.py`. One SVG with
`scripts/data_graphs.py`: same-opening O/E against lag 1-4 per language, with the shuffle and chain 95% bands.
Anything computed beyond the plan (lags 3-4 verdicts, widened cycles, per-illustration-section lag 2, a chain fitted per
language without sections) is labeled exploratory.
