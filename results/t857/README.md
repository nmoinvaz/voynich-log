# T857: independent recount of T843

**Verdict: refuted by the fixed rule.** Recomputed from `results/t843/plan.md` and `README.md` alone, T843's numbers do not come out: ZL3b rho -.200 (T843 -.318), IT2a -.197 (-.303), restricted -.237 / -.248 (-.318 / -.327). Three reading choices made in the code and not written in the plan produce the gap. With all three copied, every number matches to 4 decimals.

The qualitative result holds under every variant tried: rho <= -.15 and restricted rho <= -.075 in both readings, p_neg <= .002. This is a defect in the write-up of the rule, not in the finding.

## What the plan leaves open (concrete cases)
| # | choice in the code | plan says | effect | where |
|---|---|---|---|---|
| 1 | `<->` (text interrupted by a drawing) is deleted, so the two halves join into one word | nothing; "words `[a-z]+`" | ZL -.200 to -.309, IT2a -.197 to -.303 | `scripts/t843_menzerath.py:36` |
| 2 | page header regex `f\d+[rv]\d?` skips ZL3b's `fRos` page (Rosettes foldout, section C, language B) and its lines | nothing; "first P line of a page" | ZL gains 2 paragraphs in stratum C/B (12 vs 10), rho -.309 vs -.318, paragraph count 263 vs 261 | `scripts/t843_menzerath.py:32`, `:34` |
| 3 | `n_restricted` is the count before the stratum filter (250, 249); rho uses 228 | README column reads as the n of the restricted rho; 250 exceeds the 236 kept | none on rho; misleading column | `scripts/t843_menzerath.py:308` |

All other tag removal (`<~>`, `<@H=3>`, `<!...>`, `<%>`, `<$>`) is unambiguous once written out, and first-branch resolution of `[a:b]` follows the plan.

Choices 1 and 2 were identified after seeing the T843 numbers, so matching them is exploratory. Whether `<->` should join or separate is not settled here: the IVTFF spec PDF could not be read (compressed), so its meaning is unverified.

## Reproduction table
| quantity | T843 | plan-literal (V1) | with `<->` joined, fRos in | with `<->` joined, fRos out |
|---|---|---|---|---|
| ZL3b paragraphs >= 10 words | 261 | 263 | 263 | 261 |
| ZL3b kept / strata | 236 / 6 | 238 / 6 | 238 / 6 | 236 / 6 |
| ZL3b rho | -.3176 | -.2004 | -.3094 | -.3176 |
| ZL3b restricted rho | -.3180 | -.2371 | -.3180 | -.3180 |
| IT2a paragraphs >= 10 words | 262 | 262 | 262 | 262 |
| IT2a kept / strata | 236 / 6 | 236 / 6 | 236 / 6 | 236 / 6 |
| IT2a rho | -.3032 | -.1965 | -.3032 | -.3032 |
| IT2a restricted rho | -.3271 | -.2479 | -.3271 | -.3271 |

With choices 1 and 2 copied, these also match: stratum sizes (34, 10, 99, 32, 36, 25), restricted n 250 / 249, the line-count split (ZL -.1403, IT2a -.1585), the words-per-line split (-.3006, -.2487), and language A / B (ZL -.3237 / -.3087, IT2a -.2900 / -.3221).

My p_neg (10,000 draws) is .0001 in both; my 95% intervals are [-.446, -.186] and [-.423, -.176] against T843's [-.442, -.188] and [-.423, -.172].

## Script read
- Set iteration: every `set(...)` that drives a loop is wrapped in `sorted` (`:82`, `:130`, `:137`, `:165`). No unsorted set or `hash()` use. The F927 order bug is absent.
- Stratum filter: `blocks()` (`:82`) keeps strata with >= 8 paragraphs, and applies it to the restricted set too. `permute_within` and `rank_frac` (`:130`, `:137`) keep small strata, which only affects gate plants.

## Also noted
- README says the line-count and words-per-line split is in `beside.csv`; it is in `logs/beside_lines.log`. Its values match.
- A bug of mine, fixed before any verdict: my first parser left `<~>` and `<@H=3>` tags in place, which dropped words and gave ZL -.316. Not a T843 issue.

## Files
`plan.md`, `plan.sha256` (before any check), `checks.csv`, `recount.csv` (all variants), `beside_recount.csv`, `inference.csv`. Scripts: `scripts/t857_recount.py`, `scripts/t857_beside.py`. V1 inference rows in `checks.csv` come from an earlier run (ZL before the tag fix, so approximate).
