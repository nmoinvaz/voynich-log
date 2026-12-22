# T540 results: where do slot-regular hapax split into two common words?

Plan and rule: `plan.md`. Slots are numbered 1 to 12; a boundary `a|b` is (slot of part 1's last glyph | slot of part 2's first glyph).

## Controls

1. Voynich regular tokens / types: A 80.8 / 50.4, B 85.0 / 49.6 (pass)
2. T529 numbers: split share of all hapax A 33.2, B 41.2; regular hapax A 776 (split 36.6%), B 1161 (split 40.9%) (pass)
3. Slot map equals `eva_to_slot`, walk consumes every regular hapax: unmapped A 0, B 0; split hapax here A 284, B 475 vs T529 284, 475 (pass)
4A. Planted boundary 3|6 (238 of 238 available joins): top 3|6 share 46.0% (cap 45.6%; next 3|5 6.7%), p 0.0005 (pass)
5A. Planted random joins (450): top boundary 3|5 share 15.2%, next 2|5 11.1% (pass)
4B. Planted boundary 1|2 (272 of 272 available joins): top 1|2 share 33.5% (cap 36.4%; next 3|5 10.4%), p 0.0005 (pass)
5B. Planted random joins (450): top boundary 3|5 share 17.3%, next 3|4 10.0% (pass)

