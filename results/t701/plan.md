# T701 plan: do the opening pairs hold in each section a hand wrote?

Written and committed before the gate ran and before any observed count. The gate phase gives each group's exact expectation of the seven-pair total, 10,000 shuffled totals and the plants. It counts the seven pairs in no real group. `score` runs after the gate is pushed.

## Rule

- Manuscript statistics only. ZL3b-n primary, IT2a-n beside.
- Hand per page: the reading's own `$H` header through T668's loader (`t668_hands.paragraphs`). Pages with no `$H` are left out.
- Section per page: ZL3b's `$I` through `t459_hands.page_info()`, used for both readings (the page names are the same; the script stops if a page has no ZL header). Sections are H herbal, P pharmaceutical, B biological, S stars and recipes, C cosmological, T text only.
- Groups: each (hand, section) with at least 30 paragraphs in the reading and at least 50 lines. Paragraphs are T658's, from T668's loader. Smaller groups are listed and not gated.
- Statistic, null and p are T668's, unchanged: the total count of the seven pairs (y>o, y>d, o>q, d>q, s>q, q>ch, q>sh) among adjacent lines within paragraphs, upper line first; T658's classes; first, second and last lines fixed. Null: 10,000 shuffles of middle lines inside the group's paragraphs, `Random(701)` restarted for each group (T668's `SEED` set to 701). p is the upper tail, (1 + #null >= observed) / 10,001. The exact expectation (T658's `means`) must match the simulated mean within four standard errors.
- Power gate, on shuffles only: a group's plant raises its total, by swaps of middle lines inside paragraphs, to round(1.3701 x that group's exact expectation). 1.3701 is T658's pooled ZL ratio (647 over 472.21). 20 fresh shuffles are planted. A group is testable when at least 16 of 20 plants give p < .01 against that group's null. 20 unplanted shuffles give the false positives.
- Verdict per hand, from its testable sections (the groups of that hand, not the pools): untestable if fewer than two. Across sections if every testable section has p < .01. Section-bound if at least one has p < .01 and another has p > .05. Otherwise mixed. The overall call is untestable if no hand has two testable sections. ZL3b decides. IT2a is beside.
- Beside, descriptive: each pair's O/E per group. Section pooled over hands, for each section with at least 30 paragraphs (all hands on its pages), and herbal B hands 2 and 3 together (section H, `$L=B`, hand 2 or 3). Pools are gated like groups and get a p only when they pass. Pools do not enter the verdict.

## Groups (paragraph counts, read from the loader; no pair counts)

| Reading | Group | Paragraphs | Lines |
|---|---|---:|---:|
| ZL3b | 1, H | 179 | 1,225 |
| ZL3b | 1, P | 44 | 224 |
| ZL3b | 2, B | 89 | 744 |
| ZL3b | 2, H | 42 | 254 |
| ZL3b | 3, S | 279 | 1,119 |
| IT2a | 1, H | 193 | 1,225 |
| IT2a | 1, P | 47 | 224 |
| IT2a | 2, B | 89 | 745 |
| IT2a | 2, H | 47 | 254 |
| IT2a | 3, S | 285 | 1,118 |

Hand 1 and hand 2 each have two groups over the floor. Hand 3 has one (its 13 herbal paragraphs are under the floor) and hand 5 has none, so both are untestable by the rule. Hand 3's herbal B pages are covered only by the pooled beside group.

## Checks

- Fixture: T668's, plus section grouping (hands, section pools, herbal B pool, no-hand paragraph left out) and the 30-paragraph floor. `--mutate=sections` (every page in one section) and `--mutate=plant` (target off by one) both fail it.
- In the score phase, each hand's sections must add back to T668's hand for ZL3b: paragraphs, lines and the seven-pair total (`results/t668/score_ZL3b.json`).
- Pooled ZL pair counts must equal T658's, as T668 checks, through the planted ratio constant.

## Can the evidence go both ways?

Yes. A group can be untestable at the gate, and a testable group can have p above .05. Hand 1's pharmaceutical group (224 lines) is the smallest and may fail the gate; then hand 1 is untestable and only hand 2 can give a call.
