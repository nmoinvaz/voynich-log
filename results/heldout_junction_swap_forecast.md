# Planted-control forecast: junction weighting on the swapped held-out split (exploratory)

Command: `python3.14 -B -s scripts/heldout_junction_forecast.py A swap` and `... B swap`, exit 0, one process each at nice 10. Rows: `results/heldout_junction_swap_forecast.jsonl`. No manuscript page was scored.

Everything as `results/heldout_junction_forecast.md`, with the halves swapped: each candidate reads only the target's even-numbered pages (`heldout.halves(pages, swap=True)`: list positions 1, 3, 5, ...) and writes each odd-numbered page after the first with the real page before it as its memory (`heldout.continued(..., swap=True)`). The first page has no page before it and is not scored. Candidate seeds 21 to 25, so no candidate draw repeats the first split's seeds 11 to 15. Targets: the copying scribe of `scripts/copyjunction.py` at beta 0, 1 or 2 (c 1), seeds 97 to 101, as before. Candidates: redraw only (beta 1e-9), beta 1 and beta 2. D = gap(redraw only) - min(gap beta 1, gap beta 2).

Reading per target: supported if D >= .015 in both sections, refuted if D <= .005 in both, else undecided (the bars of T1798).

| planted beta | seed | D, A | D, B | reading |
|---:|---:|---:|---:|---|
| 0 | 97 | +0.0095 | +0.0078 | undecided |
| 0 | 98 | +0.0074 | +0.0014 | undecided |
| 0 | 99 | +0.0046 | +0.0023 | refuted |
| 0 | 100 | +0.0074 | +0.0076 | undecided |
| 0 | 101 | -0.0105 | -0.0097 | refuted |
| 1 | 97 | +0.0247 | +0.0216 | supported |
| 1 | 98 | +0.0260 | +0.0293 | supported |
| 1 | 99 | +0.0170 | +0.0216 | supported |
| 1 | 100 | +0.0194 | +0.0251 | supported |
| 1 | 101 | +0.0272 | +0.0312 | supported |
| 2 | 97 | +0.0540 | +0.0670 | supported |
| 2 | 98 | +0.0553 | +0.0759 | supported |
| 2 | 99 | +0.0610 | +0.0697 | supported |
| 2 | 100 | +0.0467 | +0.0780 | supported |
| 2 | 101 | +0.0595 | +0.0662 | supported |

| planted beta | supported | undecided | refuted |
|---:|---:|---:|---:|
| 0 | 0 | 3 | 2 |
| 1 | 5 | 0 | 0 |
| 2 | 5 | 0 | 0 |

## Gate dry run

Gate seeds 98 and 100, fixed before this forecast ran (the same as T1798's): beta 2 targets read supported at 98 and 100; beta 0 targets do not read supported at 98 (undecided) or 100 (undecided). Both gate bars pass.

## Weakest effect

Weakest effect: beta 1, the gentlest junction planted, reads supported 5 of 5 and refuted 0 of 5 (smallest D .0170 in A, .0216 in B). On the first split it read supported 4 of 5.

## Strongest competitor

Strongest competitor: the redraw-only scribe, which takes the same first-glyph counts from the fit pages but ignores the previous word's last glyph (`results/heldout_forecast.md`: without it, a candidate that takes in more of the fit pages wins whatever the true beta, 4 of 20 right). Beta 0 targets, where the redraw-only scribe is the true model, read supported 0 of 5 here. Beta 1 and beta 2 are not told apart.

The two splits score the same manuscript, so a manuscript reading here is not an independent replication of T1798: it scores the pages T1798 fit on. Pooling the two splits' D is exploratory.
