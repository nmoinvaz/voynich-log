# T1487: recount of T594

## Verdict: supported

All 61 deciding values match, and the 6 non-deciding rows of the recount match too (`checks.csv`). The control
outcomes and the call follow: the split one-off counts equal T592's, the planted control fails, and the manuscript is
not scored. No verdict is given on the dropped-space hypothesis.

Under the reviewed code's conventions every field of `results/t594/controls.json` comes out digit for digit.

| Planted text, whole section B | T594 | Recount | Blind pass | Braces deleted |
|---|---:|---:|---:|---:|
| Split one-offs | 1,516 | 1,516 | 1,494 | 1,513 |
| In order, observed | 311 | 311 | 313 | 308 |
| In order, expected | 258.9 | 258.9 | 257.5 | 250.0 |
| In-order O/E | 1.20 | 1.20 | 1.22 | 1.23 |
| Reversed O/E | 0.88 | 0.88 | 0.90 | 0.86 |
| Planted joins only, one-offs | 206 | 206 | 204 | 189 |
| Planted joins only, in-order O/E | 1.06 | 1.06 | 1.21 | 1.14 |

The gate needed 2. The recount's 1.20 is 35 standard deviations below it (SD 0.023 over 200 planting seeds; the
highest seed gives 1.29).

The committed loader reproduces the logged values, so it decides. The "Braces deleted" column is beside it.

## Blind pass

Committed before any T594, T592 or T252 code was read (`plan.md`, commit "Add the blind first pass").

- The parse was checked against the word counts of all 196 pages in `results/t590/pages.json`. Two points of the plan
  changed: `<~>` is deleted instead of separating words, and `fRos` is left out.
- One failure: with the page list shuffled cumulatively, the 22 summed 4,000-word counts did not equal T592's
  (`recount_cumulative.json`). A fresh list per draw gives all 22. This was found from the logged values, before the
  code was read.
- The planted values differ by the planting order (`recount_shuffle.json`) and stay within tolerance.

## Unstated steps

See `unstated.csv`.

## Text notes

No numerical slip found.

1. `findings.csv:668` (F667) and `results/t594/t594.md:31`: "the issue's refutation line (O/E < 1.3) would have
   rejected a mechanism that was there". That line needs both sections below 1.3, and the control planted joins in B
   only. The control shows that B would fall below it, not that the hypothesis would have been refuted.
2. `results/t594/plan.md:33` and `:42` describe the draws and the planting order loosely; see `unstated.csv`.

The claim at `results/t594/t594.md:38-40`, that T581 and T590 generate with the run-together fusion at 0, agrees with
the code (`scripts/t557_lift_boundary.py:42`, reached through `scripts/t579_tables_lift_cap.py:111`).

Not rechecked: F667's note that a rerun of T594's own script gave an identical `controls.json`.

## Exploratory, after the failed control

The issue asks for the manuscript and model rows. T594 reports none, so nothing is compared. They say nothing about
dropped spaces, since the test does not see planted ones. Pooled over seeds for the model sets (`explore.json`):

| Text | In-order O/E, whole | Reversed, whole | In-order O/E, 4,000 words | Reversed, 4,000 words |
|---|---:|---:|---:|---:|
| Voynich A | 1.12 | 0.91 | 1.20 | 0.88 |
| Voynich B | 1.23 | 0.90 | 1.45 | 0.90 |
| T581 A | 0.92 | 0.83 | 0.84 | 0.77 |
| T581 B | 1.00 | 0.63 | 0.88 | 0.72 |
| T590 A | 1.13 | 0.88 | 1.05 | 0.79 |
| T590 B | 1.22 | 0.66 | 1.06 | 0.78 |

## Runs

Python 3.14, standard library, one process at `nice -n 10`, data `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`.
Each command is `env PYTHONHASHSEED=K nice -n 10 python3.14 -B -s` followed by:

| Command | K | Exit | Output |
|---|---|---:|---|
| `scripts/t1487_recount.py OUT` | 0 to 4 | 0 | byte-identical (`recount.json`) |
| `scripts/t1487_recount.py OUT cumulative shuffle` | 0 | 0 | `recount_cumulative.json` |
| `scripts/t1487_recount.py OUT fresh shuffle` | 0 | 0 | `recount_shuffle.json` |
| `scripts/t1487_spread.py OUT` | 0, 1 | 0 | byte-identical (`spread.json`) |
| `scripts/t1487_explore.py OUT` | 0, 2 | 0 | byte-identical (`explore.json`) |
| `scripts/t1487_pair_only.py OUT` | 0, 3 | 0 | byte-identical (`pair_only.json`) |
| `scripts/t1487_check.py` | 0, 4 | 0 | byte-identical (`checks.csv`) |
