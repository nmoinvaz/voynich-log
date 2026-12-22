# T815 compatibility gate

Pliny NH 20–27, T580 `x=.25`, `p_h=.05`; three frozen seeds. No annealing or Voynich decoding ran.
References exclude every folio numbered `1 mod 4`. H2 follows T229, including the `_` word boundary. TV pools lengths 15 and above.

Archived T580 B seed 900 reproduction: lines identical, layout identical.

| Seed | Section | Reference | Generated H2 | Reference H2 | H2 difference | Length W1 | Length TV | Gate |
|---:|:---:|:---:|---:|---:|---:|---:|---:|:---:|
| 8150 | A | ZL3b | 2.2805 | 2.3360 | 0.0554 | 0.6833 | 0.1713 | FAIL |
| 8150 | A | IT2a | 2.2805 | 2.3318 | 0.0513 | 0.6060 | 0.1545 | FAIL |
| 8150 | B | ZL3b | 2.2904 | 2.0768 | 0.2136 | 0.3051 | 0.0567 | FAIL |
| 8150 | B | IT2a | 2.2904 | 2.0848 | 0.2057 | 0.2539 | 0.0551 | FAIL |
| 8151 | A | ZL3b | 2.3564 | 2.3360 | 0.0204 | 0.7636 | 0.1982 | FAIL |
| 8151 | A | IT2a | 2.3564 | 2.3318 | 0.0245 | 0.6863 | 0.1814 | FAIL |
| 8151 | B | ZL3b | 2.3716 | 2.0768 | 0.2948 | 0.3781 | 0.1005 | FAIL |
| 8151 | B | IT2a | 2.3716 | 2.0848 | 0.2869 | 0.3257 | 0.0927 | FAIL |
| 8152 | A | ZL3b | 2.2651 | 2.3360 | 0.0709 | 0.8549 | 0.1967 | FAIL |
| 8152 | A | IT2a | 2.2651 | 2.3318 | 0.0668 | 0.7777 | 0.1883 | FAIL |
| 8152 | B | ZL3b | 2.2847 | 2.0768 | 0.2079 | 0.4111 | 0.0912 | FAIL |
| 8152 | B | IT2a | 2.2847 | 2.0848 | 0.1999 | 0.3604 | 0.0937 | pass |

Gates: |ΔH2| ≤ 0.20 bit, W1 ≤ 0.50 glyph, TV ≤ 0.10. Every row must pass.

**Holdout limitation:** T580's group inventory and chart used the whole Voynich text, holdout pages included; the chart was selected on A (F639). The holdout is clean of plaintext fitting, not of glyph-group structure.

Verdict: **system-incompatible**.
