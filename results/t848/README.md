# T848: Zipf's law of abbreviation in the Voynich

**Verdict: supported by the frozen rule.** In all four cells (ZL3b and IT2a, Currier A and B) frequent word types are shorter, rho -.228 to -.245, p_neg .0001. The rho is weaker than in every natural Bible stretch of A size and at the weak edge of the Bible band at B size. It is stronger than the Naibbe cipher and inside the Timm range.

Plan: [plan.md](plan.md), hash in `plan.sha256`. Script: `scripts/t848_brevity.py`. Graph: [abbreviation.svg](abbreviation.svg).

## Result

| cell | tokens | types (3+ tokens) | rho | p_neg | 95% interval | call |
|---|---:|---:|---:|---:|---|---|
| ZL3b-A | 10,672 | 569 | -.2280 | .0001 | -.309 to -.146 | supported |
| ZL3b-B | 22,782 | 983 | -.2453 | .0001 | -.303 to -.186 | supported |
| IT2a-A | 10,534 | 567 | -.2353 | .0001 | -.314 to -.155 | supported |
| IT2a-B | 22,584 | 1,001 | -.2393 | .0001 | -.297 to -.179 | supported |

Null sd of rho (permuting lengths): .042 in A, .032 in B, so the -.15 bar sits 3.6 and 4.7 sd out. The proposal expected about 1,000 and 2,000 types; the cells hold about 570 and 990.

## Gates and controls (before any Voynich rho)

| check | result |
|---|---|
| plant-law (>= 900 of 1,000) | 992 to 1,000 |
| plant-reverse (>= 900) | 990 to 999 |
| scramble supported / reversed (<= 30 each) | 0 to 1 / 0 |
| refuted-reachable (>= 160 of 200) | 177, 199, 184, 199 |
| swap | exact in all four cells |
| determinism under `python -I`, random hash seed | byte-identical |
| natural Bible stretches called supported (>= 180 of 190) | 190 |
| permuted Bible stretches, false calls (<= 57 per direction of 1,900) | 0 and 0 |
| permuted Bible plus reverse plant called reversed (>= 900 of 1,000) | 997 |

Deviation from the issue text: T441c has 16 languages, which gives 160 stretches, not 190. I added Afrikaans, Albanian and Bulgarian (first full Bibles in alphabetical order that T441c does not use; Amharic and Arabic skipped) to reach 19 languages. Fixed in `plan.md` before any run.

## Beside (no verdict)

| set | n | rho_all min / mean / max | rho_content (below the 50 commonest) min / mean / max |
|---|---:|---|---|
| Bible A size | 95 | -.492 / -.379 / -.262 | -.390 / -.273 / -.180 |
| Bible B size | 95 | -.451 / -.349 / -.241 | -.364 / -.280 / -.190 |
| Timm A size | 60 | -.368 / -.296 / -.210 | -.302 / -.229 / -.120 |
| Timm B size | 20 | -.363 / -.318 / -.269 | -.316 / -.274 / -.229 |
| Naibbe A size | 4 | -.172 / -.155 / -.126 | -.148 / -.126 / -.091 |
| Naibbe B size | 2 | -.192 / -.189 / -.185 | -.171 / -.167 / -.164 |

| cell | rho_all | rho_content | token-level rho | letters rho |
|---|---:|---:|---:|---:|
| ZL3b-A | -.228 | -.140 | -.581 | -.227 |
| ZL3b-B | -.245 | -.227 | -.361 | -.246 |
| IT2a-A | -.235 | -.158 | -.570 | -.248 |
| IT2a-B | -.239 | -.232 | -.344 | -.238 |

At A size the content-word rho (-.14, -.16) is weaker than every Bible stretch (best -.18). At B size it sits inside the Bible band. The test says the law is present. It does not separate a worn vocabulary from a built one, as T441d found for the same measure.
