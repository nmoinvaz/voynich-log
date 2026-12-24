# T1785: page-topic share of the neighbor-word link, powered rerun

Issue #1391. Plan: [plan.md](plan.md). Measure only, no decoding.

## Verdict: supported

A larger part of the link between neighboring words is page topic in the Voynich (IT2a) than in Macer, Dioscorides or Apicius, at both page sizes. All five seeds give the same verdict alone.

![Topic share by text](topic_share.svg)

## Deciding values

| test | pages as | value | bar | result |
|---|---|---:|---:|---|
| IT2a share minus highest control | A | +.2940 (.3479 - .0538) | > +.03 | pass |
| IT2a share minus highest control | B | +.1943 (.2124 - .0182) | > +.03 | pass |

The highest control is Dioscorides at A size and Apicius at B size (.0182, against Dioscorides .0176).

| text | A share | A seeds | B share | B seeds |
|---|---:|---|---:|---|
| IT2a | .3479 | .3070 to .3734 | .2124 | .1848 to .2331 |
| Dioscorides | .0538 | .0445 to .0647 | .0176 | .0028 to .0349 |
| Apicius | .0266 | .0220 to .0312 | .0182 | .0136 to .0209 |
| Macer | .0083 | .0062 to .0104 | .0076 | .0007 to .0130 |
| ZL3b (not deciding) | .2807 | .2745 to .2913 | .1874 | .1671 to .2088 |

## Gate

Passed, and committed before the score ([gate.md](gate.md)).

| check | value | bar | result |
|---|---|---:|---|
| neighbor pairs, smallest control | 6,470 | >= 3,000 | pass |
| positive control, smallest share rise of 10 | +.0509 | >= .04 | pass |
| negative control, largest share of 10 | .0315 | <= .05 | pass |

## How to read it

**The share is a ratio, and most of the gap comes from its denominator.** The controls' word-order link is several times IT2a's. In bits, the page-topic part is much closer (computed after the score from `score.json`, not part of the rule):

| text | A link | A page topic | B link | B page topic |
|---|---:|---:|---:|---:|
| IT2a | .0787 | .0274 | .1597 | .0339 |
| Dioscorides | .3546 | .0191 | .3542 | .0063 |
| Apicius | .7324 | .0195 | .7329 | .0133 |
| Macer | .4202 | .0035 | .4203 | .0032 |

IT2a still has the most page-topic bits, but by .008 over the largest control at A size and .021 at B size. The result says that page topic is a large part of a weak link, not that Voynich pages hold far more topic than these texts.

Other limits:

* It does not show what the page-bound part is. Spelling habits and subject matter both fit.
* Each control is one text. The seed ranges measure shuffle and pairing noise, not variation between texts.
* ZL3b gives .281 at A size against IT2a's .348. It stays far above the controls.
* Macer's plant chapters average 196 words, so its A-size pages hold 200 words, not 96. Units are never split.
* The gate was not blind: T1783 had seen the plant rise by .054 to .098, as the plan says.

## Not deciding

| IT2a or ZL3b, T1776 full merge | A share | B share |
|---|---:|---:|
| IT2a | .4409 | .1894 |
| ZL3b | .4024 | .1631 |

On natural pages the controls' shares are Macer .0082, Dioscorides .0664 and Apicius .0577, all far below IT2a's.

All rows are in [score.md](score.md) and `score.json`.

## Commands

| command | exit | byte-identical |
|---|---:|---|
| `scripts/t1785_run.sh gate` (two runs) | 0, 0 | cmp 0 |
| `scripts/t1785_run.sh score` (two runs) | 0, 0 | cmp 0 |
| `python3.14 -I -B scripts/t1785_graph.py` (two runs) | 0, 0 | cmp 0 |

The run script stops if T1783's scripts or their imports differ from ceaec744. Inputs are those of T1783's [plan.md](../t1783/plan.md).

## What the plan got wrong

Nothing that changes a value or the rule.
