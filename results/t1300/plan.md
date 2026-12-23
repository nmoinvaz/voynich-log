# T1300 · Independent recount of T623

Hypothesis, rule and decision words are those of the T1300 row in tasks.csv. This file is
written before any count. Sources read first: results/t623/plan.md, README.md, t623.md and
F696. No T623 or T385 script or log is opened before the stage-1 counts are saved.

## Stages

1. Blind. `scripts/t1300_recount.py` is written from the T623 plan text alone, using my own
   parse and sampling conventions (listed in README.md, "Unstated steps"). Its counts are
   saved to `results/t1300/stage1_counts.csv` and hashed in `stage1.sha256` before anything
   else is read.
2. Reviewed conventions. The T623/T385 code is then read for the steps the plan leaves
   unstated. Each convention that differs is adopted in a second run (`stage2_*`), the
   difference is listed, and the numbers are judged under the reviewed convention. An
   unstated step is a plan defect to report, not a failing check.

Python 3 standard library only. One process, `nice -n 10`, `python3 -I -B`. Data: dl/ivtff
ZL3b-n.txt and IT2a-n.txt. No decoding of the manuscript is attempted.

## What favors and what refutes

Favors: an independent rebuild of the label sets, band and first/last matching, contrasts and
shuffle p values lands on every deciding value below. Refutes: any deciding value fails under
the reviewed conventions, with a concrete case. Undecided: a check cannot run (for example
the recipe sample draw cannot be reproduced from the plan and the code is unavailable).
Both outcomes are reachable: the counts are exact integers and the contrasts are numbers.

## Tolerances (fixed now)

| Kind | Rule |
|---|---|
| Counts (matched / eligible) | exact |
| Contrast values (pp, full bands, same labels bands, first, last, both, change) | exact to the printed 2 decimals if my recipe sample draw reproduces the reviewed draw (stage 2). If it does not, within 3 SE of my own spread over 20 other seeds for the recipe samples |
| Shuffle p (lower tail, 4,999 draws, plus one) | within 3 Monte Carlo SE, SE = sqrt(p(1-p)/4999) from my own p |
| Verdict word and cutoff calls (`p <= .01`, effect <= -.05, band) | same side of each cutoff and the same verdict word, from the plan's own rule applied to my numbers |
| Prose range "+2 to +15 points" | min and max of the Change column within the contrast tolerance |
| Controls | planted spelling control: baseline <= -.2, adjusted 0 (abs < 1e-9), plant recovered to -.20 within 1e-9 and p <= .01, dummy drops out, plant removed stops the run |

## Deciding rows

Pharmacy and Bath, both readings (ZL, IT2a): matched/eligible counts; same-label band
contrast; both-ends contrast; change; lower-tail p. Plus the range of Change over all ten
rows, the verdict word (undecided) from the plan's rule, and the control results. Zodiac,
astronomy and cosmology, and text rows are descriptive: reported, not deciding. Bath is
exploratory in T623 and is judged as such.

## Seeds

My shuffles use `random.Random(130001)` per reading and group. Recipe sample seed in stage 1
is 3855 with my own draw order (the plan names the seed but not the draw order).
