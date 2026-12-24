# T1798: junction weighting on held-out manuscript pages

**Verdict: undecided.** Junction weighting predicts the even pages a little better than redrawing alone: D is +.0148 in Currier A and +.0134 in B. Both fall short of the .015 that support needs and sit above the .005 that would refute. The gate passed 4 of 4.

Rule: [plan.md](plan.md). Page lists: [units.json](units.json). Rows: `gate_A.jsonl`, `gate_B.jsonl`, `manuscript_A.jsonl`, `manuscript_B.jsonl`.

![Each candidate's gap by section](gap.svg)

## Deciding values

A gap is the bits per glyph lost on the even pages, against a model trained on the odd pages. Lower is better. D = gap(redraw only) − min(gap beta 1, gap beta 2).

| section | redraw only | beta 1 | beta 2 | D | supported needs | refuted needs |
|---|---:|---:|---:|---:|---|---|
| A | .3777 | .3629 | .3824 | +.0148 | ≥ .015 | ≤ .005 |
| B | .3270 | .3135 | .3284 | +.0134 | ≥ .015 | ≤ .005 |

A is .0002 short of the bar and B .0016 short.

## Gate

| target beta | seed | D, A | D, B | reading | bar | result |
|---:|---:|---:|---:|---|---|---|
| 2 | 98 | +.0707 | +.0691 | supported | supported | passed |
| 2 | 100 | +.0571 | +.0783 | supported | supported | passed |
| 0 | 98 | +.0040 | −.0071 | refuted | not supported | passed |
| 0 | 100 | +.0079 | +.0010 | undecided | not supported | passed |

The 8 rows match `results/heldout_junction_forecast.jsonl` at 5 decimals. These values were seen before the plan, so the gate shows that code and data have not moved.

## Beside, not deciding

| section | candidate | gap | spread over seeds |
|---|---|---:|---:|
| A | beta 0, no step | .4640 | .0301 |
| A | redraw only | .3777 | .0335 |
| A | beta 1 | .3629 | .0229 |
| A | beta 2 | .3824 | .0289 |
| B | beta 0, no step | .3853 | .0227 |
| B | redraw only | .3270 | .0202 |
| B | beta 1 | .3135 | .0089 |
| B | beta 1.25 | .3170 | .0167 |
| B | beta 2 | .3284 | .0220 |

- D seed by seed, seeds 11 to 15:

| section | 11 | 12 | 13 | 14 | 15 |
|---|---:|---:|---:|---:|---:|
| A | +.0205 | +.0118 | −.0044 | +.0245 | +.0214 |
| B | +.0223 | +.0030 | +.0146 | +.0196 | +.0077 |

- The seeds move D by .029 in A and .019 in B. Both shortfalls are far smaller than that.
- Beta 1 is the best candidate in both sections. Beta 2 is slightly worse than redraw only. The edge-set beta 1.25 in B falls between beta 1 and beta 2.
- The redraw step alone helps far more than the weighting: it lowers the gap by .086 in A and .058 in B against no step.
- The best gap is .363 in A and .314 in B. A target of the true model leaves .22 to .32, so A is above that range.
- Against the forecast's planted D values (outside the rule): both manuscript values are above all five beta 0 targets (at most +.0097 in A, +.0011 in B). A is inside the beta 1 targets' range (+.0069 to +.0250). B is below it (+.0182 to +.0296).

## Commands

Python 3.14, standard library only, 2 processes at `nice -n 10`. `t1798_run.sh` runs A and B side by side under `PYTHONHASHSEED` 0, then 1, and `cmp`s the outputs.

| command | exit |
|---|---:|
| `git diff cae55922 -- scripts/heldout.py scripts/copyjunction.py` (empty) | 0 |
| `python3.14 -B -s scripts/t1798_run.py units` | 0 |
| `python3.14 -B -s scripts/t1798_run.py selftest` | 0 |
| `scripts/t1798_run.sh gate <scratch>` (4 runs, 2 `cmp`) | 0 |
| `python3.14 -B -s scripts/t1798_report.py gate` | 0 |
| `scripts/t1798_run.sh manuscript <scratch>` (4 runs, 2 `cmp`) | 0 |
| `python3.14 -B -s scripts/t1798_report.py manuscript` | 0 |
| `python3.14 -B -s scripts/t1798_graph.py` | 0 |

The gate was committed and pushed (aeca0691d) before any manuscript page was scored. All outputs are byte-identical between hash seeds 0 and 1.

## Limits

- Beta 1 and 2 are not told apart. D takes the better of the two, which leans it slightly up.
- The scribe family's settings are T287's, tuned on Currier B's S79 measures.
- The result concerns predicting held-out glyphs, not whether this scribe wrote the text.
- "Odd" and "even" are places in the section's page list, not folio numbers.

## The plan

Nothing in it was found wrong.

## Recommended tasks

1. **Held-out junction score on swapped halves and fresh seeds.** What: fit on the even pages, score the odd pages, generation seeds 21 to 45, same candidates and bars. Why: both sections miss .015 by less than D's seed spread, and the odd pages have never been scored. Acceptance: a planted gate at new target seeds passes before the manuscript; supported if D ≥ .015 in both sections, refuted if D ≤ .005 in both, else undecided. Depends on: T1798.
