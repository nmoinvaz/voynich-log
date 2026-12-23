# T558 results: does B's preferred split boundary (3|5) show on IT2a?

Plan and rule: `plan.md`. Boundary `a|b` = (slot of part 1's last glyph | slot of part 2's first glyph), slots 1 to 12.

## Controls

1. ZL3b through T540's own `main()`: `t540.json` identical to `results/t540/t540.json`: True (pass); T540's controls 1 to 5 are in `zl_t540/controls.md`. ZL top boundary A 3|5 B 3|5, p_max A 0.7340 B 0.0001.

## Premise: slot classifier and word counts, IT2a beside ZL3b

| Section | Text | Tokens | Readable % | Regular tokens % | Regular types % |
|---|---|---:|---:|---:|---:|
| A | ZL3b | 11,194 | 97.9 | 80.8 | 50.4 |
| A | IT2a | 11,081 | 98.6 | 80.3 | 50.5 |
| A | difference | | | -0.5 | +0.2 |
| B | ZL3b | 22,996 | 99.1 | 85.0 | 49.6 |
| B | IT2a | 22,797 | 99.1 | 84.7 | 50.2 |
| B | difference | | | -0.2 | +0.6 |

Bar: each regular share within 3 points of ZL3b. Classifier shift: False.

T529 numbers on IT2a (premise rows): A: hapax regular 848, split 34.7%, split share of all hapax 32.8, split hapax 294; B: hapax regular 1178, split 32.9%, split share of all hapax 34.1, split hapax 388

2. IT2a slot map equals `eva_to_slot`, walk consumes every regular hapax: unmapped A 0, B 0; split hapax here A 294, B 388 vs T529 measure 294, 388 (pass)
4A. Planted boundary 3|6 (278 of 278 available joins): top 3|6 share 49.0% (cap 48.6%; next 3|5 6.3%), p 0.0005 (pass)
5A. Planted random joins (450): top boundary 3|5 share 14.1%, next 2|5 9.5% (pass)
4B. Planted boundary 3|8 (236 of 236 available joins): top 3|8 share 38.7% (cap 37.8%; next 3|5 11.0%), p 0.0005 (pass)
5B. Planted random joins (450): top boundary 3|5 share 20.9%, next 3|4 10.3% (pass)

