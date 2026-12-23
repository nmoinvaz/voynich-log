# T1628: step or slope, redesigned

**Verdict: control-failed (undecided by the issue's rule).** No pair in IT2a or ZL3b passed both
planted controls, so the manuscript was not scored. The plan's bars were not changed.

IT2a was the deciding corpus; ZL3b was exploratory. Plan: `plan.md`. Twin lists from type counts:
`twins_IT2a.csv`, `twins_ZL3b.csv` (16 / 21 / 19 classes in IT2a for chsh / oqo / tk; 16 / 22 / 19
in ZL3b).

## Controls (scored first), 20 draws per cell

| corpus | pair | plant D (step / slope) | step: b2 interval < 0 (bar 18) | slope: includes 0 (bar 18) | unplanted < 0 (max 2) | decidable |
|---|---|---|---|---|---|---|
| IT2a | chsh | .0543 / .0540 | 19 | 17 | 0 | no (slope) |
| IT2a | oqo | .0332 / .0336 | 14 | 18 | 0 | no (step) |
| IT2a | tk | .0388 / .0391 | 15 | 17 | 0 | no (step, slope) |
| ZL3b | chsh | .0541 / .0543 | 20 | 13 | 1 | no (slope) |
| ZL3b | oqo | .0335 / .0334 | 15 | 16 | 1 | no (step, slope) |
| ZL3b | tk | .0391 / .0389 | 12 | 19 | 0 | no (step) |

Fewer than 2 of 3 pairs are decidable in both corpora. Per the plan, `score` wrote only the
control-failed record (`score_IT2a.json`, `score_ZL3b.json`); no observed b1, b2 or D exists.

What the table says: a step of the logged D size (a warm-up out of the first two slots) is
detectable only for ch/sh. The planted slope is missed by 1 to 7 draws, with the interval
excluding 0, so the quadratic fit has too little power to tell slope from step at these sizes
and token counts (3.5 to 4.5k tokens per pair). Unplanted false alarms are within the bar.
Informational (not deciding): in the planted-slope draws, b1's interval sat above 0 in
16/1/7 of 20 draws (IT2a chsh/oqo/tk), so the "refuted" arm is also weak. The literal
no-intercept fit gave an interval below 0 in 0 of 20 planted-step draws in every cell and
included 0 in only 0 to 5 of 20 planted-slope draws, as the plan predicted (it adds a positive
b2 to any linear rise).

## Plan choices where the rule was open

* Intercept b0 added to the quadratic (the rule's literal form is reported as secondary).
* Control null mean from 200 shuffles (scored part would use 1,000); bootstraps 1,000.
* Negative-control bar (unplanted below 0 in at most 2 of 20) added.
* Tokens with two or more t/k units excluded from tk; `@P`/`+P` loci only.
* Planting by weighted slot assignment (step: weight c on slots 1-2; slope: 1 + g(r - .5)),
  calibrated to the ZL3b D that T1607 logged.

Nothing in the plan proved wrong after seeing values. No bar was edited.

## Commands and exit codes

All from the worktree root, `python3 -I -B scripts/t1628_curve.py <cmd> dl results/t1628 <corpus>`.

| command | exit |
|---|---|
| twins IT2a, twins ZL3b | 0, 0 |
| control IT2a, control ZL3b (parallel, nice -n 10, about 10 min each) | 0, 0 |
| score IT2a (run twice; outputs byte-identical), score ZL3b | 0, 0, 0 |
| control IT2a again, PYTHONHASHSEED=0 and 3 (no `-I`, so the variable applies) | 0, 0; `control_IT2a.json` and `.md` byte-identical to the first run |

Hash seeds 1, 2, 4 and the ZL3b control were not rerun. The code sorts every set-derived list and
seeds each draw from a string, so no dependence on set order is expected.

## Files

`scripts/t1628_curve.py`, `results/t1628/{plan.md, twins_*.csv, control_*.json, control_*.md,
score_*.json}`. Nothing is committed or pushed (no credentials).

## Open leads (not run)

* A larger control: more draws per cell cannot fix a power gap; a pooled test over the three
  pairs, or a lower-variance curvature statistic (for example the contrast of the mean share in
  slots 1-2 against slots 3 to end), would need its own plan and controls.
* The plant size is the claimed drift D, so a warm-up of that size sits at the limit of what
  3.5 to 4.5k tokens per pair can show.
