# T668 plan: are the seven opening pairs shared by every hand?

Written and committed before any observed count. The gate phase computes the exact expectation of the seven-pair total in each hand, 10,000 shuffled totals and the plants. It does not count the seven pairs in any real hand. `score` runs after this file is pushed.

## Rule as run

- Readings: ZL3b-n (primary), IT2a-n beside. Hand is the page's `$H` header in the file read. Pages with no `$H` are left out. Paragraphs, languages and lines come from T658's loader (T644's `load`), so each hand's paragraphs are the paragraphs T658 used.
- Statistic: the total count of the seven pairs (y>o, y>d, o>q, d>q, s>q, q>ch, q>sh) among adjacent lines within paragraphs, upper line first. T658's classes, with bench gallows counted with k, t, p, f.
- Null: T658's shuffle of middle lines (first, second and last lines fixed) inside each hand's paragraphs. 10,000 draws, `Random(668)` restarted for each hand. p is the upper tail, (1 + #null >= observed) / 10,001. The exact total expectation comes from T658's `means` and must match the simulated mean within four standard errors.
- A hand with fewer than 50 lines is not gated and is untestable.
- Gate, on shuffles only: a hand's plant raises its seven-pair total, by swaps of middle lines inside paragraphs, to round(1.3701 x that hand's exact expectation). 1.3701 is T658's pooled ZL ratio, 647 observed over 472.21 expected. 20 fresh shuffles are planted. A hand is testable when at least 16 of 20 plants give p < .01 against that hand's null. 20 unplanted shuffles give the false positives.
- Verdict: untestable if fewer than two hands pass. Shared if every testable hand has p < .01. One hand's if exactly one testable hand has p < .01 and every other testable hand has p > .05. Otherwise mixed. ZL3b decides. IT2a is beside.
- Beside: each pair's O/E in every hand. Hand 1 against Currier A without hand 1 (pages with `$L=A` and a hand other than 1), with its gate.
- Davis's map: the released map (`nmf_6_map.csv`) is not on the Mac mini. The only disagreement on record is T656's: f85r2 is hand 4 in the map and hand 2 in ZL. The beside reading `ZL3b_davis` moves f85r2 to hand 4. Pages with `$L` set but no `$H` are left out in both.

## Paragraphs and lines per hand

| Reading | Hand | Paragraphs | Lines | Adjacent pairs | Exact expected total |
|---|---|---:|---:|---:|---:|
| ZL3b | 1 | 227 | 1,477 | 1,250 | 204.90 |
| ZL3b | 2 | 164 | 1,227 | 1,063 | 154.09 |
| ZL3b | 3 | 292 | 1,180 | 888 | 102.81 |
| ZL3b | 5 | 16 | 94 | 78 | 8.08 |
| ZL3b | A minus hand 1 | 7 | 80 | 73 | 7.54 |
| IT2a | 1 | 244 | 1,477 | 1,233 | 204.88 |
| IT2a | 2 | 174 | 1,228 | 1,054 | 154.44 |
| IT2a | 3 | 299 | 1,179 | 880 | 98.85 |
| IT2a | 5 | 16 | 94 | 78 | 8.17 |
| IT2a | A minus hand 1 | 9 | 80 | 71 | 7.33 |
| ZL3b Davis | 2 | 160 | 1,205 | 1,045 | 149.92 |
| ZL3b Davis | 4 | 4 | 22 | | |

Hand 4 has no paragraph text in ZL except f85r2. Hand 5 and A minus hand 1 are too small for the rule's planted strength to reach p < .01.

## Power gate

| Reading | Hand | Null mean | Null sd | Totals needed for p < .01 | Planted total | Plants completed | Detected of 20 | False of 20 | Gate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| ZL3b | 1 | 204.74 | 9.14 | 227 | 281 | 20 | 20 | 0 | testable |
| ZL3b | 2 | 154.13 | 8.11 | 174 | 211 | 20 | 20 | 0 | testable |
| ZL3b | 3 | 102.82 | 4.31 | 114 | 141 | 20 | 20 | 0 | testable |
| ZL3b | 5 | 8.05 | 2.11 | 14 | 11 | 20 | 0 | 0 | untestable |
| ZL3b | A minus 1 | 7.55 | 2.01 | 13 | 10 | 20 | 0 | 0 | untestable |
| IT2a | 1 | 204.93 | 9.09 | 227 | 281 | 20 | 20 | 0 | testable |
| IT2a | 2 | 154.39 | 8.17 | 174 | 212 | 20 | 20 | 0 | testable |
| IT2a | 3 | 98.79 | 4.34 | 110 | 135 | 20 | 20 | 0 | testable |
| IT2a | 5 | 8.13 | 2.03 | 14 | 11 | 20 | 0 | 0 | untestable |
| IT2a | A minus 1 | 7.33 | 1.95 | 13 | 10 | 20 | 0 | 0 | untestable |
| ZL3b Davis | 2 | 149.90 | 8.12 | 170 | 205 | 20 | 20 | 0 | testable |

Result: hands 1, 2 and 3 pass in ZL3b and in IT2a, with no false positives in 20 unplanted shuffles. Hand 5 and Currier A without hand 1 fail, at 0 of 20, because the planted excess (about 3 hits) cannot reach the cut (14 and 13 of about 8). The Davis reading leaves hands 1, 2 and 3 testable and hand 4 under the 50-line floor. Three hands pass the gate, so the verdict cannot be untestable.

## Checks

- Fixture: hand grouping, the Davis move of f85r2, a no-hand paragraph, a Currier A paragraph outside hand 1, the seven-pair total, plant bookkeeping (fixed lines kept, middle inventory kept, target reached) and exact expectation against enumeration on a toy paragraph. `--mutate=hands` (pools every paragraph as hand 1) and `--mutate=plant` (target off by one) both fail the fixture.
- T658's `fixture` for the means.
- In the score phase, the pooled ZL pair counts must equal T658's seven counts (94, 114, 130, 119, 75, 63, 52) before any hand is scored.
