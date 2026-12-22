# T732 plan: do GC2a's words at ZL's drawing gaps carry the restart pairs? (exploratory)

Fixed before any observed value. The gap positions are ZL's (T729: GC2a marks none), so only the glyph readings are GC2a's.

## Pairs and mapping

- Pairs: T721's 452 ZL3b post-stem pairs, as T343 pairs them. The script rebuilds them and stops if their page and classes differ from T721's.
- A pair maps to a reading when the line of each word has the same token count in ZL3b and in that reading (T653's one-to-one criterion, with tokens split as T442's reader splits them), the ZL line has no `<~>`, and both words read as EVA letters there. The word is the one at the same token index as ZL's. GC2a is read through the T442 pooled GC table.
- M: pairs mapped in ZL3b and GC2a. M3: pairs of M also mapped in IT2a.
- The mapping inventory (counts only: 452 pairs, M 172 on 65 pages, M3 120 on 57 pages) was run before this file; no class, total or O/E was.

## Statistic, null and gate

- T721's: the seven-pair total, exchange null within pages (10,000 draws, `Random(732)`), O/E with a page-bootstrap interval (2,000 draws, seed 732), upper-tail p = (1 + #draws at or above)/(10,001).
- Gate first, on exchanged data only: plant 1.37 times the exact expectation into 20 exchanged copies of the mapped pairs' own class pools; testable if at least 16 of 20 are detected at p < .05. Run for GC2a on M (decides the verdict), ZL3b on M and IT2a on M3 (descriptive).

## Verdict (GC2a on M)

| Gate | p | Interval low | Verdict |
|---|---|---|---|
| not passed | any | any | untestable |
| passed | < .05 | > 1 | carries the pairs |
| passed | < .05 | <= 1 | mixed |
| passed | >= .05 | any | does not carry |

The issue's "else mixed" is read as the p < .05 case where the page bootstrap does not agree. Reported beside, not part of the verdict: ZL3b on M, and ZL3b, IT2a and GC2a on M3 (the three readings on the same pairs); ZL3b on all 452; per-pair and same-glyph O/E.

## Checks

`fixture` covers the mapping (equal count, unequal count, unreadable word, `<~>`, missing line), the verdict table and T721's fixture. Mutations `index` (word one token early) and `loose` (no equal-count rule) fail it. The ZL pairs are checked against T721's, and ZL mapped onto itself must return the same rows and words.
