# T979 · Are one-off words thinner at the top of a page?

**Refuted.** The top half of a Voynich page holds no fewer one-off words than its bottom half. ZL3b
gives R = 1.037 (p = .083) and IT2a gives R = 1.021 (p = .33). Timm's generator thins the top of
its own pages to a median R of .908.

![R per reading, with controls](t979.svg)

[Plan](plan.md) · [Gate and controls](gate.json) · [Score](score.json)

## Result

R is one-off words in top-half lines over the number expected by chance, within page and words per
line.

| Measure | ZL3b | IT2a |
|---|---:|---:|
| strata | 406 | 398 |
| lines | 1,870 | 1,869 |
| words in top lines | 8,749 | 8,507 |
| one-off words in top lines | 1,001 | 957 |
| expected | 965.7 | 937.5 |
| R | 1.037 | 1.021 |
| p, two-sided exact | .083 | .333 |
| R - 1.96 sd / E (refuted above .93) | .996 | .980 |

Neither reading is "top richer" (R >= 1.05 with p < .01).

## Gate, 200 shuffled copies per arm

| Reading | Arm | Mean R | Supported | Refuted | Required | Pass |
|---|---|---:|---:|---:|---|---|
| ZL3b | 10% plant | .900 | 197 | 0 | supported >= 160 | yes |
| ZL3b | no plant | .999 | 1 | 180 | supported <= 5, refuted >= 140 | yes |
| IT2a | 10% plant | .899 | 198 | 0 | supported >= 160 | yes |
| IT2a | no plant | .999 | 1 | 186 | supported <= 5, refuted >= 140 | yes |

## Natural control, 10 stretches per text

| Text | Mean R | Calls |
|---|---:|---:|
| Latin | .996 | 1 |
| Italian | .998 | 1 |
| German | 1.003 | 0 |
| English | .978 | 0 |
| Pliny | 1.000 | 0 |

It passes at the limit: 2 of 50 stretches call, and 2 are allowed. English is the text furthest
from 1, at .022 against a limit of .025.

Generator control: 19 of Timm's 20 texts read "supported" (14 required), with R from .863 to .950.

## Beside, no verdict

| Selection | ZL3b R | ZL3b p | IT2a R | IT2a p |
|---|---:|---:|---:|---:|
| A pages | 1.031 | .46 | .996 | .95 |
| B pages | 1.039 | .12 | 1.034 | .21 |
| paragraph last lines dropped | 1.022 | .37 | 1.020 | .42 |
| drawing-gap lines dropped | 1.037 | .10 | 1.021 | .36 |
| page thirds | 1.071 | .023 | 1.051 | .11 |

No row is below 1 in a way that matters. The thirds lean the other way, short of p < .01.

## Limits

* This rules out the thinning that Timm's generator shows, not every form of copying. A copyist who
  took sources from an earlier page need not leave the top of a page short of new words.
* Timm's texts were read on the generator's own 29-line pages. Its thinning at Voynich page lengths
  was not measured.
* The filed margins and power came from a pilot that also dropped paragraph last lines. The rule's
  text was followed, so the run has more lines and more power. The verdict is the same either way:
  see the "paragraph last lines dropped" row, whose lower bounds are .975 and .973.
* The swap plant draws 10% of the top one-off words at random over all strata. A thinning confined
  to a few pages was not planted.

## Checks

* `scripts/t979_run.py` gives byte-identical `gate.json`, `score.json` and logs with and without
  `-I`.
* A separate count, sharing no code and using the closed-form mean and variance, matches T, E and sd
  in both readings.
* The script's selftest checks the exact distribution against brute force, and that the plant keeps
  type counts and line lengths.

## Run

```
t979_run.py REPO DL results/t979 selftest
t979_run.py REPO DL results/t979 gate
t979_run.py REPO DL results/t979 score
t979_graph.py results/t979
```
