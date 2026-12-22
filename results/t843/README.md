# T843: paragraph size against word length, redesign of T834 (issue #446)

**Verdict: supported.** In both readings a longer paragraph holds shorter words: combined rho -.318 (ZL3b) and -.303 (IT2a), p .0001, restricted rho -.318 and -.327. Every gate and control passed first.

![rho](menzerath.svg)

## Acceptance
| item | bar | ZL3b | IT2a |
|---|---|---|---|
| rho | <= -.15 | -.3176 | -.3032 |
| p_neg | <= .05 | .0001 | .0001 |
| restricted rho (first and last lines out) | <= -.075 | -.3180 | -.3271 |
| 95% interval | refuted if inside (-.20, +.20) | [-.442, -.188] | [-.423, -.172] |
| reversed | rho >= +.15 | no | no |

The interval half-width is about .13, as sized. Neither interval is inside +-.20, and both are far from zero.

## Gates (1,000 copies, plants on stratum-permuted x)
| gate | bar | ZL3b | IT2a |
|---|---|---|---|
| plant-short (-.30) | >= 900 | 993 | 991 |
| plant-long (+.30) | >= 900 | 999 | 994 |
| scramble supported | <= 30 | 12 | 13 |
| scramble reversed | <= 30 | 14 | 14 |
| refuted-reachable (200 copies) | >= 100 | 134 | 123 |
| swap | exact | pass | pass |
| determinism (`python -I`, PYTHONHASHSEED=random) | identical | gates and controls identical, score identical | |

## Controls
| control | bar | result |
|---|---|---|
| Latin cut, supported / reversed false calls | <= 30 | 0 / 0 |
| 20 Timm texts, supported / reversed | <= 30 | 0 / 1 |
| Latin plus plant | >= 900 | 1000 |
| positive control | rho <= -.15 | Dioscorides -.651 (p .0001); Apicius -.031 (p .345) |

## Beside, no verdict
| set | n | rho |
|---|---|---|
| ZL3b, letters | 236 | -.289 |
| IT2a, letters | 236 | -.243 |
| ZL3b, pages as units | 185 | -.284 |
| IT2a, pages as units | 185 | -.299 |
| ZL3b language A / B | 142 / 107 | -.324 / -.309 |
| IT2a language A / B | 142 / 107 | -.290 / -.322 |

## Post hoc split (not in the frozen plan, no verdict)
`logs/beside_lines.log`, same statistic with x replaced:

| x | ZL3b | IT2a |
|---|---|---|
| words in the paragraph (frozen) | -.318 | -.303 |
| lines in the paragraph | -.140 | -.158 |
| words per line | -.301 | -.249 |

Words and lines correlate .86, words and words per line .20. The size link is as strong against words per line as against paragraph size, and weaker against line count. That fits F494 (a fixed right margin gives long lines shorter words): the paragraph effect may be the same line-fit effect measured one level up. The frozen question is answered; this split is the caveat.

## Not independent
ZL3b and IT2a share the same 236 paragraphs, so the agreement is a reading check, not a replication.

## Files
`plan.md` and `plan.sha256` (frozen), `gates.csv`, `controls.csv` and parts, `determinism.csv`, `scores.csv`, `beside.csv`, `verdicts.csv`, `menzerath.svg`, `logs/`. Scripts: `t843_menzerath.py` (reader, gates, controls, merge, score), `t843_nullsd.py`, `t843_beside_lines.py`, `t843_graph.py`.
