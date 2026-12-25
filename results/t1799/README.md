# T1799: junction weighting on held-out manuscript pages, halves swapped

**Verdict: undecided.** On the swapped split, D is +.0070 in Currier A and +.0149 in Currier B. Neither reaches the .015 that support needs, and both are above the .005 that would refute. B is short by .00013. The gate passed 4 of 4.

Rule: [plan.md](plan.md). Page lists: [units.json](units.json). Rows: `gate_A.jsonl`, `gate_B.jsonl`, `manuscript_A.jsonl`, `manuscript_B.jsonl`. Tables: `gate.txt`, `manuscript.txt`.

This reading stands on its own. T1798's undecided stands.

![Each candidate's gap by section, this split and T1798's](gap.svg)

## Deciding values

A gap is the bits per glyph lost on the scored pages, against a model trained on the fit pages. Lower is better. D = gap(redraw only) − min(gap beta 1, gap beta 2).

| section | redraw only | beta 1 | beta 2 | D | supported needs | refuted needs |
|---|---:|---:|---:|---:|---|---|
| A | .3679 | .3609 | .3699 | +.0070 | ≥ .015 | ≤ .005 |
| B | .3199 | .3050 | .3160 | +.0149 | ≥ .015 | ≤ .005 |

Unrounded: A +.007013273, B +.014873868.

## Gate

| target beta | seed | D, A | D, B | reading | bar | result |
|---:|---:|---:|---:|---|---|---|
| 2 | 98 | +.0553 | +.0759 | supported | supported | passed |
| 2 | 100 | +.0467 | +.0780 | supported | supported | passed |
| 0 | 98 | +.0074 | +.0014 | undecided | not supported | passed |
| 0 | 100 | +.0074 | +.0076 | undecided | not supported | passed |

All 30 rows the forecast script printed are identical to `results/heldout_junction_swap_forecast.jsonl`. These values were seen before the plan, so the gate shows that code and data have not moved.

## Beside, not deciding

| section | candidate | gap | spread over seeds | T1798 gap |
|---|---|---:|---:|---:|
| A | redraw only | .3679 | .0341 | .3777 |
| A | beta 1 | .3609 | .0501 | .3629 |
| A | beta 2 | .3699 | .0285 | .3824 |
| B | redraw only | .3199 | .0108 | .3270 |
| B | beta 1 | .3050 | .0154 | .3135 |
| B | beta 2 | .3160 | .0200 | .3284 |

D seed by seed, seeds 21 to 25:

| section | 21 | 22 | 23 | 24 | 25 | D | T1798 D |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | +.0073 | −.0050 | +.0224 | +.0013 | +.0209 | +.0070 | +.0148 |
| B | +.0174 | +.0218 | +.0088 | +.0109 | +.0156 | +.0149 | +.0134 |

- The seeds move D by .027 in A and .013 in B. B's shortfall is far smaller than that.
- Beta 1 is the best candidate in both sections, as in T1798.
- Against the forecast's planted D values on this split (outside the rule):

| planted beta | D range, A | D range, B |
|---:|---|---|
| 0 | −.0105 to +.0095 | −.0097 to +.0078 |
| 1 | +.0170 to +.0272 | +.0216 to +.0312 |
| 2 | +.0467 to +.0610 | +.0662 to +.0780 |

  A's manuscript value is inside the beta 0 range and below the beta 1 range. B's is between the two ranges.

## Commands

Python 3.14, standard library only, 2 processes at `nice -n 10`. `t1799_run.sh` runs A and B side by side. The gate runs under `PYTHONHASHSEED` 0; the manuscript under 0, then 1, and the two are compared with `cmp`.

| command | exit |
|---|---:|
| `git diff 6b650538 -- scripts/heldout.py scripts/copyjunction.py scripts/heldout_junction_forecast.py` (empty) | 0 |
| `python3.14 -B -s scripts/t1799_run.py units` | 0 |
| `python3.14 -B -s scripts/t1799_run.py selftest` | 0 |
| `scripts/t1799_run.sh gate <scratch>` (`heldout_junction_forecast.py A swap` and `B swap`) | 0 |
| `python3.14 -B -s scripts/t1799_report.py gate` | 0 |
| `scripts/t1799_run.sh manuscript <scratch>` (4 runs, 2 `cmp`) | 0 |
| `python3.14 -B -s scripts/t1799_report.py manuscript` | 0 |
| `python3.14 -B -s scripts/t1799_run.py check A` and `check B` | 0 |
| `python3.14 -B -s scripts/t1799_graph.py b095d19b9` | 0 |

The plan (647ad1c01) and the gate (537fd4839) were committed and pushed before any manuscript page of this split was scored. Manuscript outputs are byte-identical between hash seeds 0 and 1.

`check` was added after the scores. It calls `heldout.cgap` once per candidate with all five seeds, and every mean and spread equals the stored per-seed run (`check.txt`). The manuscript step was rerun with the edited runner and its output did not change.

## Limits

- Beta 1 and 2 are not told apart. D takes the better of the two, which leans it slightly up.
- The scribe family's settings are T287's, tuned on Currier B's S79 measures.
- The first page of each section is not scored.
- The two splits score the same manuscript, so this is not an independent replication of T1798. Pooling their D would be exploratory and was not done.
- The result concerns predicting held-out glyphs, not whether this scribe wrote the text.

## The plan

Nothing in it was found wrong.
