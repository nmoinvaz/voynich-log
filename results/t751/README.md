# T751 · Untestable by the gate, but IT2a's joins follow ZL's doubtful pattern strongly, including at gaps ZL does not doubt

[Plan](plan.md) · [Tables](tables.md) · [Gate](gate.md)

**Untestable by the fixed rule.** The 2:1 plant was detected in 15 of 20 copies (need 16), so the call is untestable and every value below is descriptive. The gate failed by one copy. It had little to work with: IT2a joins only 467 of 14,574 ZL gaps on the 2,069 matched lines.

Descriptively the pairs agree. Across the 46 classes with at least 30 ZL gaps, IT2a's join rate against ZL's doubtful rate has Spearman +0.889. Exchanging IT2a's joins within each line gives a null mean of +0.520 and a 10,000-draw upper-tail p of 0.0001, the smallest the test can report. The null is high because IT2a mostly joins at ZL's commas (416 of 1,163 comma gaps, 36%). The exchange keeps each line's join count, so lines with more joins and more doubtful classes raise the null.

| Statistic (All) | Pairs | Spearman | Null mean | Upper-p |
|---|---:|---:|---:|---:|
| IT2a join vs ZL doubtful (decides) | 46 | +0.889 | +0.520 | 0.0001 |
| IT2a join vs GC2a doubtful | 46 | +0.878 | +0.463 | 0.0001 |
| IT2a join vs ZL doubtful, all ZL lines | 46 | +0.865 | +0.501 | 0.0001 |
| IT2a inner-cut rate vs ZL doubtful | 26 | -0.496 | +0.051 | 0.9982 |
| Post hoc: joins at ZL period gaps only | 42 | +0.686 | +0.130 | 0.0001 |

Sections A and B agree with All on the main statistic (+0.912 and +0.850, both p 0.0001).

![IT2a join rate against ZL doubtful rate by class](t751.svg)

- **Post hoc, not in the plan:** among the 13,411 ZL period gaps IT2a joins 51 (0.4%). Their pair rates still rank with ZL's doubtful rates in All (+0.686 against a null of +0.130) and in B (+0.664, null -0.031). In A they do not clear the null (+0.346, p 0.074). The gate did not cover this.
- **Gate power:** the planted effect was 2:1. The observed join rates span 0% to 44% across classes, a much steeper pattern, so the failed gate reflects the planted strength and the 467 joins, not an insensitive statistic. The rule still calls it untestable.
- **Splits inside ZL words:** IT2a cuts 209 of 58,796 inner positions. The 26 classes with enough positions rank opposite to ZL's doubtful rate (-0.496, p 0.998).
- **GC2a beside:** ZL's and GC2a's doubtful rates correlate at +0.930 on the 46 classes, as T745 found.
