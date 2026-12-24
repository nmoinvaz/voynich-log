# T1783: do Voynich pages keep their words to themselves more than herbal and recipe pages?

**Verdict: control-failed.** The planted Latin Bible raised the topic share by .054 to .098, under the .10 bar in all 10 runs. The manuscript was not scored, so the question is open.

No topic share of IT2a, ZL3b, Macer, Dioscorides or Apicius was computed.

## Gate

The rule is in [plan.md](plan.md). Every value is in [gate.md](gate.md).

| check | bar | pages as | value | verdict |
|---|---|---|---|---|
| Macer neighbor pairs | at least 3,000 | | 9221 | pass |
| Dioscorides neighbor pairs | at least 3,000 | | 9711 | pass |
| Apicius neighbor pairs | at least 3,000 | | 6470 | pass |
| Positive: planted minus raw share, 5 seeds | at least +.10 in each | A | +.0597 to +.0982 (mean +.0793) | **fail, 0 of 5** |
| Positive: planted minus raw share, 5 seeds | at least +.10 in each | B | +.0537 to +.0866 (mean +.0740) | **fail, 0 of 5** |
| Negative: share with lines dealt at random | at most .05 in size | A | -.0058 to +.0348 | pass |
| Negative: share with lines dealt at random | at most .05 in size | B | -.0006 to +.0263 | pass |

The mean rise fails too, at either page size. No reading of the gate passes.

## Why the plant fell short

Looked at after the gate, on the Latin Bible only. Not deciding. Means of 5 seeds, from [diag.md](diag.md):

| pages as | text | link, bits | beyond page topic | link minus beyond | topic share |
|---|---|---:|---:|---:|---:|
| A | raw | .3551 | .3358 | .0193 | .0544 |
| A | planted | .2128 | .1845 | .0283 | .1337 |
| B | raw | .3575 | .3420 | .0155 | .0433 |
| B | planted | .2145 | .1894 | .0251 | .1172 |

* The plant changes 20% of words and adds only .009 to .010 bits of page topic.
* It also removes .14 bits of link, since a respelled word no longer pairs as its plain form does.
* So the share rises by about .08, short of the .10 the rule asked for.

## What this leaves

* The statistic saw the plant: every rise is positive. That does not change the verdict, as the bar was fixed at .10.
* One seed's share moves by about .03 with the shuffles alone (A, lines dealt at random: -.006 to +.035). The rule's margin is .03, so a redesign should use more shuffles.

## Commands

| command | exit | note |
|---|---|---|
| `scripts/t1783_run.sh gate` | 0 | two runs byte-identical; the verdict is the file's last line, `gate: fail` |
| `python3.14 -I -B scripts/t1783_diag.py`, twice | 0 | outputs byte-identical |
| `scripts/t1783_run.sh score` | not run | the gate failed |

`scripts/t1783_score.py` is committed with the plan and has never run.

## The plan

No error found. It added the negative control to the issue's gate, and that control passed, so the addition changes nothing.
