# Planted-control forecast: does junction weighting improve held-out prediction? (exploratory)

Command: `python3.14 -B -s scripts/heldout_junction_forecast.py A` and `... B`, exit 0, one process each at nice 10. Rows: `results/heldout_junction_forecast.jsonl`. No manuscript page was scored.

Targets are the copying scribe of `scripts/copyjunction.py` writing from a real section's pages (ZL, as S79 reads them) at beta 0, 1 or 2 (c 1), seeds 97 to 101. Each candidate reads only the target's odd pages (layout, 147 commonest words, junction counts) and writes each even page with the real page before it as its memory (`heldout.continued`). Its gap is the bits per symbol on the even pages of a glyph 4-gram Kneser-Ney model trained on its pages, less the same model trained on the odd pages, averaged over seeds 11 to 15. Candidates: redraw only (beta 1e-9: the step redraws each first glyph from the odd pages' first-glyph counts with no junction weighting), beta 1 and beta 2. D = gap(redraw only) - min(gap beta 1, gap beta 2).

Reading per target: supported if D >= .015 in both sections, refuted if D <= .005 in both, else undecided.

| planted beta | seed | D, A | D, B | reading |
|---:|---:|---:|---:|---|
| 0 | 97 | -0.0037 | +0.0011 | refuted |
| 0 | 98 | +0.0040 | -0.0072 | refuted |
| 0 | 99 | +0.0097 | -0.0039 | undecided |
| 0 | 100 | +0.0079 | +0.0010 | undecided |
| 0 | 101 | +0.0039 | -0.0058 | refuted |
| 1 | 97 | +0.0222 | +0.0184 | supported |
| 1 | 98 | +0.0201 | +0.0182 | supported |
| 1 | 99 | +0.0069 | +0.0296 | undecided |
| 1 | 100 | +0.0250 | +0.0290 | supported |
| 1 | 101 | +0.0179 | +0.0227 | supported |
| 2 | 97 | +0.0570 | +0.0692 | supported |
| 2 | 98 | +0.0707 | +0.0691 | supported |
| 2 | 99 | +0.0552 | +0.0694 | supported |
| 2 | 100 | +0.0571 | +0.0783 | supported |
| 2 | 101 | +0.0517 | +0.0753 | supported |

| planted beta | supported | undecided | refuted |
|---:|---:|---:|---:|
| 0 | 0 | 2 | 3 |
| 1 | 4 | 1 | 0 |
| 2 | 5 | 0 | 0 |

## Gate dry run

Gate seeds 98 and 100, run above: beta 2 targets read supported at 98 and 100; beta 0 targets do not read supported at 98 (refuted) or 100 (undecided). Both gate bars pass.

## Weakest effect

Weakest effect: beta 1, the gentlest junction planted, reads supported 4 of 5 and refuted 0 of 5. A weaker junction would mostly read undecided.

## Strongest competitor

Strongest competitor: the redraw-only scribe, which takes the same first-glyph counts from the odd pages but ignores the previous word's last glyph. Without it, any candidate that takes in more of the odd pages wins whatever the true beta (`results/heldout_forecast.md`, 4 of 20 right). Beta 1 and beta 2 are not told apart (D compares redraw only against the better of the two).

A target written by the true model trails its own odd pages by about .22 to .32 bits per symbol, the floor this family reaches.
