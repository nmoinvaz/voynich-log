# T782: do herbal pages of the same plant share words? (issue #385, exploratory)

**Answer.** Not at the filed bar. In ZL3b the 14 same-plant pairs share +.028 more of the shorter page's tokens than matched pages of other plants (p .043, bar .0125). IT2a gives +.033 (p .025, bar .05), but its gate called 4 of 20 random pair sets (limit 2), so the filed rule leaves the call **undecided**. Arum (f27r, f28r, f42r) carries most of the excess; without it ZL3b p is .20.

![T782](t782.svg)

Raw: this folder. Plan, groups and gate: `plan.md` (committed before the score, with the disclosed draft value +.021, p .07). Script: `scripts/t782_plant.py`; fixture passes and seven mutations fail it.

Disagreement with the draft: the final ZL3b excess (+.028, p .043) differs from the draft (+.021, p .07). The final null draws groups whole from non-group pages only, with 10,000 draws.

Post hoc, not gated: IT2a gate b at 400 random sets calls 14 (3.5% at alpha .05); ZL3b calls 5 (1.25% at alpha .0125). Four of 20 looks like a high draw, not a broken null. The rule as filed stands.


## Gate: 20 copies each, plant = x% of the later page's words drawn from its partner

| Reading | Groups | Pairs | Null mean | Null sd | Alpha | 1% | 2% | 3% (need 16) | 4% | 5% | Random sets called (limit 2) | Testable |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| ZL3b | 9 | 14 | 0.1606 | 0.0163 | 0.0125 | 16 | 20 | 20 | 20 | 20 | 1 | yes |
| IT2a | 9 | 14 | 0.1547 | 0.0163 | 0.05 | 20 | 20 | 20 | 20 | 20 | 4 | no |

## Shared tokens over the shorter page, pairs 4+ herbal pages apart

| Reading | Pages | Pairs | Observed | Null mean | Null 95% | Excess | p | Needed p | Call |
|---|---:|---:|---:|---:|---|---:|---:|---:|---|
| ZL3b | 127 | 14 | 0.1889 | 0.1606 | 0.1301 to 0.1933 | +0.0282 | 0.0434 | 0.0125 | does not pass |
| IT2a | 127 | 14 | 0.1875 | 0.1547 | 0.1237 to 0.1872 | +0.0328 | 0.0246 | 0.05 | passes |

Overall: **undecided**.

## ZL3b: by group (tokens)

| Group | Pairs | Observed | Null mean | Null 95% | p | Without this group: observed | p |
|---|---:|---:|---:|---|---:|---:|---:|
| scabiosa | 2 | 0.1667 | 0.1177 | 0.0548 to 0.1932 | 0.096 | 0.1926 | 0.086 |
| silene | 1 | 0.2414 | 0.2024 | 0.0820 to 0.3478 | 0.237 | 0.1848 | 0.055 |
| thistle | 2 | 0.0881 | 0.1196 | 0.0658 to 0.2011 | 0.839 | 0.2057 | 0.020 |
| boragine | 3 | 0.1719 | 0.1368 | 0.0724 to 0.2103 | 0.186 | 0.1935 | 0.078 |
| tamus | 1 | 0.1759 | 0.1766 | 0.0606 to 0.3158 | 0.462 | 0.1899 | 0.037 |
| herba paris | 1 | 0.1887 | 0.1903 | 0.0714 to 0.3284 | 0.483 | 0.1889 | 0.039 |
| crassulatea | 1 | 0.1449 | 0.1903 | 0.0800 to 0.3284 | 0.762 | 0.1922 | 0.025 |
| arum | 2 | 0.3049 | 0.1924 | 0.1005 to 0.2952 | 0.014 | 0.1695 | 0.200 |
| artichoke | 1 | 0.2581 | 0.2195 | 0.0805 to 0.3534 | 0.248 | 0.1835 | 0.056 |

## ZL3b: pairs

| Group | Pages | Languages | Apart | Tokens | Shared share | Matched controls' mean |
|---|---|---|---:|---|---:|---:|
| scabiosa | f10r f33v | AB | 45 | 90 113 | 0.189 | 0.118 |
| scabiosa | f10r f34r | AB | 46 | 90 142 | 0.144 | 0.118 |
| silene | f8v f11r | AA | 5 | 116 58 | 0.241 | 0.202 |
| thistle | f40v f54r | BA | 27 | 105 109 | 0.114 | 0.120 |
| thistle | f41r f54r | BA | 26 | 97 109 | 0.062 | 0.119 |
| boragine | f30v f46v | AB | 32 | 62 110 | 0.113 | 0.116 |
| boragine | f30v f56r | AA | 51 | 62 101 | 0.274 | 0.171 |
| boragine | f46v f56r | BA | 19 | 110 101 | 0.129 | 0.123 |
| tamus | f17v f49r | AA | 63 | 134 108 | 0.176 | 0.177 |
| herba paris | f5r f15v | AA | 19 | 53 69 | 0.189 | 0.190 |
| crassulatea | f3r f13v | AA | 19 | 114 69 | 0.145 | 0.190 |
| arum | f27r f42r | AA | 30 | 93 137 | 0.301 | 0.191 |
| arum | f28r f42r | AA | 28 | 68 137 | 0.309 | 0.193 |
| artichoke | f40v f50r | BB | 19 | 105 93 | 0.258 | 0.219 |

## ZL3b: post hoc, the 30 commonest herbal words dropped (no gate)

| Pairs | Observed | Null mean | Null 95% | p |
|---:|---:|---:|---|---:|
| 14 | 0.0812 | 0.0649 | 0.0455 to 0.0861 | 0.0639 |

Dropped: daiin chol s chor dy or dar shol chy aiin y ol sho cthy dain ar chey shy shor dal chedy o okaiin chdy oky oty cho qotchy dol chckhy

## ZL3b: post hoc, pairs under 4 pages apart (left out of the rule)

| Group | Pages | Apart | Shared share |
|---|---|---:|---:|
| scabiosa | f33v f34r | 1 | 0.283 |
| thistle | f40v f41r | 1 | 0.093 |
| primula | f39v f40r | 1 | 0.402 |
| arum | f27r f28r | 2 | 0.118 |
## IT2a: by group (tokens)

| Group | Pairs | Observed | Null mean | Null 95% | p | Without this group: observed | p |
|---|---:|---:|---:|---|---:|---:|---:|
| scabiosa | 2 | 0.1522 | 0.1124 | 0.0456 to 0.1901 | 0.142 | 0.1933 | 0.043 |
| silene | 1 | 0.2632 | 0.1940 | 0.0805 to 0.3281 | 0.146 | 0.1816 | 0.040 |
| thistle | 2 | 0.0922 | 0.1178 | 0.0600 to 0.1846 | 0.779 | 0.2033 | 0.011 |
| boragine | 3 | 0.1568 | 0.1304 | 0.0683 to 0.2037 | 0.218 | 0.1958 | 0.033 |
| tamus | 1 | 0.1404 | 0.1708 | 0.0580 to 0.3208 | 0.677 | 0.1911 | 0.014 |
| herba paris | 1 | 0.2182 | 0.1818 | 0.0714 to 0.3208 | 0.287 | 0.1851 | 0.029 |
| crassulatea | 1 | 0.1642 | 0.1818 | 0.0714 to 0.3208 | 0.570 | 0.1893 | 0.017 |
| arum | 2 | 0.3161 | 0.1853 | 0.0901 to 0.2892 | 0.005 | 0.1660 | 0.164 |
| artichoke | 1 | 0.2472 | 0.2151 | 0.0920 to 0.3291 | 0.289 | 0.1829 | 0.029 |

## IT2a: pairs

| Group | Pages | Languages | Apart | Tokens | Shared share | Matched controls' mean |
|---|---|---|---:|---|---:|---:|
| scabiosa | f10r f33v | AB | 45 | 92 109 | 0.174 | 0.112 |
| scabiosa | f10r f34r | AB | 46 | 92 144 | 0.130 | 0.112 |
| silene | f8v f11r | AA | 5 | 119 57 | 0.263 | 0.194 |
| thistle | f40v f54r | BA | 27 | 106 111 | 0.123 | 0.118 |
| thistle | f41r f54r | BA | 26 | 97 111 | 0.062 | 0.117 |
| boragine | f30v f46v | AB | 32 | 63 111 | 0.079 | 0.110 |
| boragine | f30v f56r | AA | 51 | 63 99 | 0.270 | 0.165 |
| boragine | f46v f56r | BA | 19 | 111 99 | 0.121 | 0.116 |
| tamus | f17v f49r | AA | 63 | 134 114 | 0.140 | 0.171 |
| herba paris | f5r f15v | AA | 19 | 55 70 | 0.218 | 0.182 |
| crassulatea | f3r f13v | AA | 19 | 114 67 | 0.164 | 0.182 |
| arum | f27r f42r | AA | 30 | 91 140 | 0.319 | 0.184 |
| arum | f28r f42r | AA | 28 | 67 140 | 0.313 | 0.187 |
| artichoke | f40v f50r | BB | 19 | 106 89 | 0.247 | 0.215 |

## IT2a: post hoc, the 30 commonest herbal words dropped (no gate)

| Pairs | Observed | Null mean | Null 95% | p |
|---:|---:|---:|---|---:|
| 14 | 0.0800 | 0.0624 | 0.0435 to 0.0831 | 0.0475 |

Dropped: daiin chol chor s dy or dar shol aiin chy cthy sho ol dain chey shy y ar shor chedy dal okaiin chdy oky qotchy chckhy oty cthol chody dol

## IT2a: post hoc, pairs under 4 pages apart (left out of the rule)

| Group | Pages | Apart | Shared share |
|---|---|---:|---:|
| scabiosa | f33v f34r | 1 | 0.266 |
| thistle | f40v f41r | 1 | 0.124 |
| primula | f39v f40r | 1 | 0.371 |
| arum | f27r f28r | 2 | 0.134 |
