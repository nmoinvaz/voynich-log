# T834: paragraph size against word length (issue #437)

**Verdict: untestable.** Five of seven gate rows failed their frozen bars, so no manuscript rho was computed. The controls all passed, including the positive control (Dioscorides rho -.646).

The failures are in my own plan, not in the data. The pooled within-stratum rho has a null sd of .089 (not the ~.065 of a plain n=236 correlation), because the large H|A stratum (99 paragraphs) dominates the pooled ranks. That puts the rho bar of .15 almost exactly at the one-sided p = .05 point.

## Gates (1,000 copies, plants on stratum-permuted x)
| reading | gate | calls | bar | result |
|---|---|---|---|---|
| both | swap flips rho | exact | exact | pass |
| ZL3b | plant-short (-.20) | 739 | >= 800 | FAIL |
| ZL3b | plant-long (+.20) | 671 | >= 800 | FAIL |
| ZL3b | scramble | 92 | <= 70 | FAIL |
| IT2a | plant-short | 683 | >= 800 | FAIL |
| IT2a | plant-long | 815 | >= 800 | pass |
| IT2a | scramble | 94 | <= 70 | FAIL |

## Controls
| control | result | bar |
|---|---|---|
| Latin cut into random paragraphs | 1 false call / 1,000 | <= 70 |
| 20 Timm texts cut the same way | 4 / 1,000 | <= 70 |
| Latin plus plant-short | 892 / 1,000 | >= 800 |
| Positive control: Dioscorides (1,944 paragraphs, books) | rho -.646, p .0001 | rho <= -.15 |
| Apicius (185 recipes), info | rho +.023, p .60 | |

## Why the gates fail
`logs/nullsd.log` (post hoc, permuted x only, no manuscript pairing): the null sd of rho is .0895 (ZL3b) and .0890 (IT2a); P(rho <= -.15) = .048 and .045, P(rho >= +.15) = .048 and .045.
- Scramble: a call needs rho past .15 and p <= .05 in either direction. Each tail is already about 4.7% at that rho, so the union is about 9.4% (92 and 94 seen). A bar of 70 was never reachable.
- Plants: a mean rho of -.20 against sd .089 detects about 71% at best (739 and 683 seen). A bar of 800 was never reachable at that plant size.
Same lesson as T830: size the plant so the bar can be reached.

## What a follow-up would need (not done)
Weight the strata equally (mean of within-stratum rho, or z-scored ranks) so the null sd falls toward .07; plant at about -.30; count scramble calls per direction (bar 70 each way) or call on p alone. Dioscorides (-.65) shows the effect exists in prose at chapter scale, so the Menzerath question is testable once the gates fit the sd.

## Files
- `plan.md`, `plan.sha256`: frozen plan (708fc3df...).
- `gates.csv`, `controls.csv`, `controls_part{0,1,2}of3.csv`: gates and controls. A full rerun in a scratch folder was byte-identical.
- `logs/`: reader, gates, controls, merge, nullsd.
- `scripts/t834_menzerath.py` (reader, gates, controls, merge, score; score refuses on a failed gate), `scripts/t834_nullsd.py`.
