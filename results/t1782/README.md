# T1782: powered rerun of the matched merge on languages (issue #1388)

**Verdict: refuted, narrowly.** IT2a A's median G, 0.6550, is at or below the deciding languages'
median of 0.6711. IT2a B's, 0.8013, is above the median but below the 95th percentile. Under this
merge both the Voynich and the languages lose word link.

![Median G of 65 languages, with IT2a A and B](t1782.svg)

## Deciding values

| Value | Bar | IT2a A | IT2a B |
|---|---|---:|---:|
| Median G over seeds 1786 to 1790 | | 0.6550 | 0.8013 |
| Supported | each above 0.9269, the languages' 95th percentile | no | no |
| Refuted | either at or below 0.6711, the languages' median | yes | no |
| Deciding languages at or above it | | 41 of 65 | 8 of 65 |

## Gate

| Item | Bar | Value | Result |
|---|---|---|---|
| Deciding languages reaching 60 to 65% | at least 40 | 65 of 65 | pass |
| IT2a A and B reach the range | every seed | yes, 62.5% | pass |
| Planted Latin G minus raw Latin G | at least .3 in 5 of 5 seeds | 5 of 5, .58 to .70 | pass |

## How narrow

- A is .016 under the median. Its seeds run from 0.54 to 0.82, and 3 of 5 are under the median.
- With random classes (not deciding) A's median G is 0.7830, above the languages' median.
- ZL3b (not deciding) reads the same way: A 0.6490, B 0.8239.
- All 77 languages (not deciding) give the same outcome: median 0.6646, 95th percentile 0.9119.

## What this does and does not show

- 1 of 65 deciding languages has median G above 1 (Chamorro, 1.08). The IT2a sections do not.
- So the issue's first reading does not arise: the Voynich does not gain under this merge.
- Its second does not either: languages do not gain. This says nothing on whether T1776's gain is a
  by-product of merging, since this merge adds 3 classes and reaches only part of the types.

## What the plan got wrong

- It did not check that 5 seeds can place IT2a A against the median. They barely do.
- It forecast a control margin of .50 to .68 and got .58 to .70. No verdict depends on it.

## Commands

| Command | Exit (both runs) | Two runs identical |
|---|---:|---|
| `scripts/t1782_run.sh count` | 0 | yes |
| `scripts/t1782_run.sh gate` | 0 | yes |
| `scripts/t1782_run.sh score` | 0 | yes |
| `python3.14 -B -s scripts/t1782_graph.py` | 0 | not compared |

Inputs and hashes are in `plan.md`. Every language's values are in `score.md`.
