# T529 results: do slot-irregular hapax types split into two common words?

Plan and rule: `plan.md`. Measures: `t463_slots.classify_word`, `t252_joins.joins` cut rule.

## Controls

1. Voynich regular tokens / types: A 80.8 / 50.4, B 85.0 / 49.6 (pass)
2. Voynich split share of hapax types: A 33.2, B 41.2 (pass)
3A. T526 A seed 570 saved text: split 28.05 (saved 28.05), regular types 43.73 (saved 43.73) (pass)
3B. T526 B seed 570 saved text: split 37.52 (saved 37.52), regular types 35.71 (saved 35.71) (pass)
4. Cipher f .15 ratios (irregular / regular split share), all 12 texts >= 2: A 4.15, 6.62, 8.61, 5.74, 3.98, 5.07; B 4.25, 4.45, 4.61, 4.97, 4.30, 4.81 (pass)
5. Negative control, regenerated cipher at f 0, s 2 (seeds 570 to 572): ratios A 0.37, 0.46, 0.58; B 0.32, 0.60, 0.81 (reported, not pass/fail)

