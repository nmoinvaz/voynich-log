# T630 plan: does he alternate his line openers, with a plant the test can see?

Written before any T630 scoring. Voynich only, descriptive. Depends on T612 (F699), T586 (F685), F325.

T612 could not score: its planted 10% alternation was found in 20/20 of A but only 12/20 of B. A later power check
(T612 `power.md`, exploratory) found 20% of pages planted gave 20/20 in A and in B. T630 registers the same test with the
plant at 20% of pages, so the comparison of the Voynich against the chain can run if the plant is visible.

Everything else is T612 unchanged (`scripts/t612_alternation.py` imported, not copied): same data (ZL3b running-text
lines, languages A and B, T586's loader), units, shuffle null, first-order chain null, readings, cycles. Differences:

| Item | T612 | T630 |
|---|---|---|
| Planted share of pages | 10% | 20% |
| Seeds (shuffle / chain / controls) | 612 / 6121 / 6120 | 630 / 6301 / 6300 |

## Process (the scribe's hand)

A 15th-century scribe lifts the pen at the end of a line and returns to the left margin. T586 found his first stroke
steered by the opening above (same glyph avoided; O/E .39 A, .58 B). F325 found the opening two lines up repeated more
than a shuffle gives (O/E 1.20 A, 1.21 B). Two mechanisms:

1. **One-line tie suffices.** He glances only at the line just above and avoids its opening. A first-order chain then
   repeats line i at line i+2 more than a shuffle, with no look at line i.
2. **Alternation or cycle.** He keeps two (ABAB) or three (ABCABC) openers going and looks two or three lines up. Line
   i+2 repeats line i beyond what the chain gives.

## What favors, what refutes

| Outcome | Reading |
|---|---|
| Favors alternation | lag-2 same-opening O/E above the chain's one-sided 95th percentile in both A and B |
| Refutes it (one-line tie suffices) | lag-2 O/E at or below the chain's 95th percentile in both A and B |
| Mixed (undecided) | one language above, one not |
| Control-failed | a required control fails; the Voynich is not scored |
| Capped at undecided | the supplementary false-alarm control fails |

The evidence can deliver both outcomes: the chain null is the strongest alternative (the one-line tie fitted to the
same pair table), and the plant tests that the comparison sees alternation.

## Controls (run first; output kept even if failed)

Required:

1. F685 and F325 values reproduced: lag-1 same-opening O/E .39 A, .58 B; adjacent pairs 1443 A, 2384 B; F325's screen
   lag-2 1.20 A, 1.21 B (two decimals). This script's own lag-2 value is reported beside it (flag if over .10 apart).
2. Planted alternation on 20% of pages (rounded): 20 datasets per language, openings permuted within page, then on the
   chosen pages every opening replaced by an alternation of two different glyphs from the six commonest, random phase.
   Chain refitted to the dataset itself. Found = lag-2 O/E above that chain's 95th percentile. Pass: found >= 18/20 in
   both A and B.

Supplementary (a failure caps the verdict at undecided):

3. False alarms <= 3/20 in each of four cells: within-page shuffles of the real openings and chain-generated datasets,
   per language.
4. Shuffle null mean within .5% of the exact expectation.

If control 1 or 2 fails, report control-failed and do not score the Voynich.

## Decision

Lag 2, inside paragraphs, one-sided chain 95th percentile, A and B. Shuffle null: openings permuted within page, 2,000
draws, Random(630). Chain null: first-order, per illustration section (sections under 150 inside pairs pooled), 1,000
draws, regenerated on the real page layout; first lines of paragraphs drawn independently. Lags 3 and 4, per-section
lag 2, a language-wide chain and widened cycles are exploratory.

## Cycles (descriptive)

Strongest directed 2-cycle and 3-cycle among the 20 top lag-1 cells (E >= 5, ranked by (O-E)/sqrt(E)), as in T612.
The count of closing windows is compared with the chain's draws, cycle fixed from the data.

## Output

`results/t630/`: `plan.md`, `controls.md`, `controls.json`, `t630_A.json`, `t630_B.json`, `t630.md`, `t630.svg`.
Scripts: `scripts/t630_alternation.py` (sets 20% and the seeds, calls T612's stages), `scripts/t630_graph.py`.
One SVG with `scripts/data_graphs.py`: same-opening O/E against lag 1-4 per section, shuffle and chain 95% bands.
