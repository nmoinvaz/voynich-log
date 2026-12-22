# T805 report: is B's three-word excess carried by a few strings or many? (exploratory)

Plan hash: `83f4c8503c90bb491eb48d4794235607ace75061fcb2fcbab66a90bd66b0cf8d`. Plan, plant sizes, both gates and both placebos were committed before any observed B R.

## Call: **many-strings**

R is not above its bar in either reading, and every gate and placebo passed. The margin is thin: the observed R sits 3.3% (ZL3b) and 4.7% (IT2a) above the null mean and under the bar by 0.028 and 0.004. See the notes.

## Plant sizes (10 paired bases, Random(8050); target: the filed excess added to X)

| Reading | Plant | Target added | Size | Added at the size |
|---|---|---|---|---|
| ZL3b | conc | 24 | rate 0.00229 | 24.0 |
| ZL3b | spread | 24 | 12 strings | 23.7 |
| IT2a | conc | 15 | rate 0.00157 | 15.1 |
| IT2a | spread | 15 | 7 strings | 14.0 |

## Null: 1,000 Eulerian-trail bases per reading, B cell

| Reading | X mean | D mean | R mean | R sd | R bar (95th pct) |
|---|---|---|---|---|---|
| ZL3b | 97.3 | 45.3 | 2.150 | 0.057 | 2.250 |
| IT2a | 91.2 | 42.7 | 2.140 | 0.058 | 2.244 |

## Gate: 20 planted bases per plant, 16 of 20 needed

| Reading | Plant | Passes when | Found | Gate | Median planted R | Median planted X | Added to X (mean) |
|---|---|---|---|---|---|---|---|
| ZL3b | conc | R above bar | 20/20 | pass | 2.529 | 124 | +24.6 |
| ZL3b | spread | R not above bar | 20/20 | pass | 2.111 | 118 | +24.1 |
| IT2a | conc | R above bar | 17/20 | pass | 2.381 | 101 | +12.6 |
| IT2a | spread | R not above bar | 20/20 | pass | 2.157 | 104 | +14.6 |

## Placebo A: A's pages against A's own null (R must not be above its bar)

| Reading | X | D | R | Null mean R | Bar | Above |
|---|---|---|---|---|---|---|
| ZL3b | 48 | 24 | 2.000 | 2.098 | 2.227 | no |
| IT2a | 40 | 20 | 2.000 | 2.150 | 2.333 | no |

## Placebo Timm: T795's 20 texts in the B layout, each against its own 1,000 bases (at most 3 of 20 above)

| Reading | Texts above bar | Median R | Median null mean R | Median bar | Result |
|---|---|---|---|---|---|
| ZL3b | 1/20 | 2.141 | 2.100 | 2.210 | pass |
| IT2a | 1/20 | 2.164 | 2.109 | 2.214 | pass |

| Seed | ZL3b R | ZL3b bar | ZL3b above | IT2a R | IT2a bar | IT2a above |
|---|---|---|---|---|---|---|
| 420253 | 3.937 | 4.600 | no | 4.036 | 4.656 | no |
| 942170 | 2.000 | 2.182 | no | 2.042 | 2.133 | no |
| 476153 | 2.091 | 2.214 | no | 2.120 | 2.182 | no |
| 518766 | 2.250 | 2.392 | no | 2.209 | 2.351 | no |
| 172964 | 2.094 | 2.167 | no | 2.190 | 2.217 | no |
| 308881 | 3.076 | 3.049 | yes | 2.911 | 3.062 | no |
| 320502 | 2.000 | 2.115 | no | 2.031 | 2.120 | no |
| 811853 | 2.000 | 2.167 | no | 2.000 | 2.125 | no |
| 921158 | 2.250 | 2.452 | no | 2.189 | 2.550 | no |
| 206951 | 2.000 | 2.125 | no | 2.000 | 2.118 | no |
| 357627 | 2.171 | 2.206 | no | 2.088 | 2.189 | no |
| 253621 | 3.288 | 3.460 | no | 3.185 | 3.636 | no |
| 198774 | 2.148 | 2.233 | no | 2.240 | 2.200 | yes |
| 626918 | 2.000 | 2.143 | no | 2.000 | 2.100 | no |
| 30896 | 2.222 | 2.310 | no | 2.268 | 2.322 | no |
| 447365 | 2.791 | 3.000 | no | 2.811 | 3.000 | no |
| 139924 | 2.042 | 2.190 | no | 2.050 | 2.200 | no |
| 164836 | 2.028 | 2.162 | no | 2.059 | 2.222 | no |
| 405690 | 3.375 | 3.800 | no | 3.465 | 3.600 | no |
| 57080 | 2.133 | 2.160 | no | 2.138 | 2.211 | no |

## Observed B

| Reading | X | D | R | Null mean R | Bar | R over null mean | Null bases with R at or above | Against the bar |
|---|---|---|---|---|---|---|---|---|
| ZL3b | 120 | 54 | 2.222 | 2.150 | 2.250 | +3.3% | 11.1% | not above |
| IT2a | 112 | 50 | 2.240 | 2.140 | 2.244 | +4.7% | 5.5% | not above |

## Beside: no gate, no verdict

| Reading | Statistic | Observed | Null mean | Bar (95th pct) |
|---|---|---|---|---|
| ZL3b | slots of the five commonest strings | 19 | 15.8 | 18.0 |
| ZL3b | slots of one word repeated | 3 | 1.2 | 4.0 |
| IT2a | slots of the five commonest strings | 18 | 15.1 | 18.0 |
| IT2a | slots of one word repeated | 3 | 1.1 | 4.0 |

## Notes

* The call is **many-strings** by the rule: R is not above its bar in either reading. It is a call of no detected concentration, not proof of spread. The observed R (2.222, 2.240) sits above the null mean (2.150, 2.140) in both readings, 11.1% and 5.5% of null bases reach it, and it is 0.028 (ZL3b) and 0.004 (IT2a) under the bar.
* Where the plants put R: the concentrated plant gives 2.25 to 2.70 (ZL3b) and 2.16 to 2.59 (IT2a), found in 20 and 17 of 20 against bars of 2.25 and 2.24; the spread plant gives 2.04 to 2.17 and 2.10 to 2.21, under the bar in 20 and 20 of 20. The observed R is above all 20 spread plants in both readings. In ZL3b it falls between the two ranges. In IT2a it falls inside the concentrated range, 0.004 under the bar. The data are not clearly on the spread side; they are not found on the concentrated side either. IT2a's concentrated gate passed with 17 of 20, 1 above the 16 needed.
* The excess is about 24 (ZL3b) and 15 (IT2a) slots in a total X of 120 and 112. Against a null sd of 0.057 and 0.058, the concentrated plant moves R by +0.38 and +0.24 (medians) and the spread plant by -0.04 and +0.02. The gate shows the two extremes (3 strings against 12 and 7 single copies). An excess of intermediate concentration, for example 6 strings, was not planted and is not separated from either.
* Placebos held: Timm's texts, which carry no cross-page excess (F886), put R above its bar in 1 and 1 of 20 (3 allowed), and A is not above its bar in either reading (R 2.000 against 2.227; 2.000 against 2.333). The placebos could have failed on real text and did not. They show R is quiet on real text with no excess; they do not show it is sensitive to a small one.
* Beside, no verdict: the five commonest cross-page strings hold 19 (ZL3b) and 18 (IT2a) of the slots, against null means of 15.8 and 15.1 and bars of 18 and 18: above the bar in ZL3b and at or under it in IT2a. Slots of one word repeated: 3 and 3 against null means 1.2 and 1.1 and bars of 4 and 4: not above.
* Interpretation stays out of the call. Many strings fits ordinary words and short phrases recurring across pages, a shared session, topic or exemplar spreading across the pages of a quire (F893 put the excess in the same-quire class, descriptively), or chance. Formula, copying, session and topic are not told apart.
* The optional string-swap placebo was not run (plan fill 5).
* Exploratory. B only; the bar is a 95th percentile of 1,000 bases. Scaled bars proved lenient in T719 and T720 (Bibles clear them).

