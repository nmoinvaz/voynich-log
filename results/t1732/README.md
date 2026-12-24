# T1732: does the shared stroke lean hold on the words all three transcriptions read alike?

**Verdict: supported.** On the tokens that `IT2a`, `ZL3b` and `GC2a` read the same, the run-length
twins of one stroke still lean together on a page. The mean product is 0.934, p = .0001. On all tokens
it is 1.042. Under the issue's rule the shared lean is in the ink.

Issue #1338. Method and rule: [plan.md](plan.md), pushed before anything was counted. No decoding.

![Mean product on consensus and on all tokens against the consensus null](shared_lean.svg)

## Deciding values

| Step | Value | Bar | Result |
|---|---|---|---|
| Positive control: shared ±.6 copies with p < .01 | 20 of 20 | at least 18 | pass |
| Calibration: independent-twin copies with p < .01 | 0 of 20 | at most 1 | pass |
| Forecast: shared ±.6 copies with p < .01 | 1,000 of 1,000 | at least 970 | pass |
| Mean product on consensus tokens | 0.934 | | |
| p (no draw of 10,000 at or above) | .0001 | < .01 supported, > .05 refuted | **supported** |

The consensus null has a median of -0.011, a 99th percentile of 0.228 and a largest draw of 0.487.

## By class (not deciding)

| Twins | Pairs, consensus | Mean product | p | Pairs, all tokens | Mean product | p |
|---|---|---|---|---|---|---|
| all | 534 | 0.934 | .0001 | 574 | 1.042 | .0001 |
| `e` | 416 | 0.476 | .0001 | 440 | 0.533 | .0001 |
| `i` | 118 | 2.549 | .0001 | 134 | 2.714 | .0001 |

Nearly every pair is in Currier B: 533 of 534. Currier A has one pair, so it says nothing either way.

## Alignment

All 3,833 `IT2a` paragraph lines have their locus in both witnesses. 5,506 of 5,987 twin tokens (92%)
are read alike. T1729 kept 2,509.

| Lines of `IT2a` | `ZL3b` | `GC2a` |
|---|---|---|
| different word count | 1,115 | 1,711 |
| locus absent | 0 | 0 |

| File | Paragraph lines | Mid-line twin tokens | Agrees with `IT2a`'s twin token | Share kept |
|---|---|---|---|---|
| `IT2a` | 3,833 | 5,987 | | 92.0% |
| `ZL3b` | 3,897 | 6,129 | 5,699 | 89.8% |
| `GC2a` | 3,890 | 6,489 | 5,685 | 84.9% |

"Share kept" is the 5,506 consensus tokens over the file's own twin tokens, by `IT2a`'s twin list.

| `IT2a` twin tokens | Count |
|---|---|
| all | 5,987 |
| consensus | 5,506 |
| disagree | 481 |
| consensus on lines where all three have the same word count | 2,516 |
| consensus on other lines | 2,990 |

| Design | T1712 | Consensus |
|---|---|---|
| Cells | 323 | 298 |
| Twin pairs on a page | 574 | 534 |

## Disagreed tokens

The statistic on tokens where the readings differ could not be computed. With 481 tokens, no page and
class has two twins that qualify. So this test does not say whether the disputed tokens lean.

## What this does and does not show

* A lean that came only from the readings the three files dispute would be gone here. It is still there.
* It does not rule out a counting habit the three transcribers share.
* It does not rule out a smaller part of the lean coming from the transcriber. The value on consensus
  tokens is lower than on all tokens, and no test here says why.
* It says nothing about why the lean exists: longer runs by the scribe, or anything else in the ink.

## Commands

Python 3.14, standard library, `nice -n 10`.

| Command | Exit |
|---|---|
| `python3.14 -B -s scripts/t1732.py check` | 0 |
| `bash scripts/t1732_phase.sh align <dl>` | 0 |
| `bash scripts/t1732_phase.sh control <dl>` | 0 |
| `bash scripts/t1732_phase.sh calibration <dl>` | 0 |
| `bash scripts/t1732_phase.sh forecast <dl>` | 0 |
| `bash scripts/t1732_phase.sh score <dl>` | 0 |
| `bash scripts/t1732_repeat.sh <dl> <scratch>` | 0 |
| `python3.14 -B -s scripts/t1732_graph.py` | 0 |

The repeat remade the five output files under hash seeds 1 to 4. All 20 comparisons with the seed-0
files are byte-identical, so no value depends on set order.

## What the plan got wrong or left out

* It set aside tokens on lines a witness lacks. There are none: the 12 and 11 lines T1729 counted as
  absent were short lines under its 4-word floor. "Not consensus" and "disagree" are then the same
  set.
* It listed the disagreed-token statistic without checking that it could be computed.
* The issue scores calibration first and the task message the positive control first. The control ran
  first. All three gates ran before the score.

## Files

| File | Holds |
|---|---|
| `alignment.json` | lines, tokens kept, consensus cells |
| `control_IT2a.json` | 20 shared-lean copies |
| `calibration_IT2a.json` | 20 independent-twin copies |
| `forecast_IT2a.json` | power from counts alone |
| `score_IT2a.json` | the value on consensus, disagreed and all tokens |
| `shared_lean.svg` | the graph above |
