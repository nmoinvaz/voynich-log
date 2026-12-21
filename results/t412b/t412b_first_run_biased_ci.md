## T412b: run lengths of e and i, spelled or counted?

Frame share R = excess I(length; frame) / H(length), null = length shuffled within page (100x); 95% page bootstrap.

### Controls (Bible words poured into the Voynich's ZL lines)

| Text | Letter | Runs | Lengths 1/2/3/4+ | R (95%) |
|---|---|---:|---|---|
| Latin | r | 8347 | 0.93 / 0.07 / 0.00 / 0.00 | 0.588 (0.624 to 0.677) |
| Latin | s | 10467 | 0.96 / 0.04 / 0.00 / 0.00 | 0.632 (0.659 to 0.704) |
| Latin | l | 3901 | 0.87 / 0.13 / 0.00 / 0.00 | 0.595 (0.648 to 0.706) |
| Italian | l | 7963 | 0.83 / 0.17 / 0.00 / 0.00 | 0.773 (0.781 to 0.815) |
| Italian | t | 5444 | 0.88 / 0.12 / 0.00 / 0.00 | 0.696 (0.719 to 0.768) |
| Italian | s | 6717 | 0.87 / 0.13 / 0.00 / 0.00 | 0.772 (0.792 to 0.829) |
| Italian | c | 5096 | 0.89 / 0.11 / 0.00 / 0.00 | 0.759 (0.769 to 0.819) |
| German | l | 3538 | 0.79 / 0.21 / 0.00 / 0.00 | 0.746 (0.754 to 0.807) |
| German | t | 5735 | 0.91 / 0.09 / 0.00 / 0.00 | 0.721 (0.733 to 0.776) |
| German | n | 12281 | 0.97 / 0.03 / 0.00 / 0.00 | 0.581 (0.571 to 0.629) |
| Latin, r lengths redrawn in all runs (free) | r | | | -0.003 |
| Latin, r lengths redrawn in half the runs | r | | | 0.124 |

Lowest natural R 0.581; controls pass (free <= .05, natural >= .5, free < half < natural).

### Voynich

| Text | Glyph | Runs | Lengths 1/2/3/4+ | R (95%) | Reading |
|---|---|---:|---|---|---|
| ZL A | e | 2557 | 0.71 / 0.26 / 0.03 / 0.00 | 0.140 (0.222 to 0.299) | partly free |
| ZL A | i | 1959 | 0.22 / 0.76 / 0.02 / 0.00 | 0.139 (0.181 to 0.275) | partly free |
| ZL B | e | 9721 | 0.66 / 0.31 / 0.02 / 0.00 | 0.170 (0.211 to 0.271) | partly free |
| ZL B | i | 4535 | 0.42 / 0.55 / 0.03 / 0.00 | 0.087 (0.116 to 0.204) | counted |
| IT A | e | 2579 | 0.71 / 0.26 / 0.03 / 0.00 | 0.130 (0.216 to 0.286) | partly free |
| IT A | i | 1967 | 0.22 / 0.76 / 0.02 / 0.00 | 0.143 (0.193 to 0.298) | partly free |
| IT B | e | 9785 | 0.66 / 0.31 / 0.03 / 0.00 | 0.174 (0.218 to 0.275) | partly free |
| IT B | i | 4553 | 0.43 / 0.55 / 0.03 / 0.00 | 0.090 (0.122 to 0.191) | counted |
| Timm generator | e | 2273 | 0.55 / 0.44 / 0.01 / 0.00 | 0.099 (0.115 to 0.196) | descriptive |
| Timm generator | i | 2589 | 0.54 / 0.43 / 0.03 / 0.00 | 0.085 (0.111 to 0.164) | descriptive |
| Naibbe cipher | e | 15761 | 0.59 / 0.37 / 0.04 / 0.00 | 0.268 (0.314 to 0.341) | descriptive |
| Naibbe cipher | i | 7605 | 0.44 / 0.52 / 0.04 / 0.00 | 0.235 (0.272 to 0.303) | descriptive |

### Exploratory: what else sets the length, given the frame (excess bits, z)

| Text | Glyph | Line's last word | Next word's first glyph | Previous word's last glyph | Page |
|---|---|---|---|---|---|
| ZL A | e | -0.0013 (-0.6) | -0.0021 (-0.4) | -0.0115 (-1.7) | +0.0041 (0.8) |
| ZL A | i | +0.0018 (0.5) | -0.0027 (-0.4) | +0.0087 (1.7) | +0.0129 (2.1) |
| ZL B | e | +0.0005 (0.5) | +0.0017 (0.6) | +0.0053 (2.4) | +0.0260 (6.5) |
| ZL B | i | +0.0037 (1.7) | +0.0072 (1.8) | +0.0060 (1.8) | +0.0895 (14.8) |
| IT A | e | -0.0002 (-0.1) | -0.0102 (-1.3) | -0.0114 (-1.8) | +0.0046 (0.7) |
| IT A | i | +0.0024 (0.7) | -0.0067 (-0.8) | +0.0026 (0.5) | +0.0108 (1.6) |
| IT B | e | +0.0007 (0.7) | +0.0052 (1.9) | +0.0043 (2.2) | +0.0288 (7.5) |
| IT B | i | +0.0012 (0.6) | +0.0090 (1.8) | +0.0050 (1.1) | +0.0882 (14.0) |

Verdict: e A: partly free; e B: partly free; i A: partly free; i B: counted.
