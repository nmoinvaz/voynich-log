# T464 controls

Calibration: 720 random settings of the undocumented knobs, scored on running text only; best max deviation 0.038.

Frozen setting: `{"p_novel": 0.4, "p_copy": 0.3, "lam": 3, "p_global": 0.5, "top_n": 20, "flat": true, "tokw": false, "p_reuse_last": 0, "max_glyphs": 6, "p_suggest": 0.3, "max_repeat": 3}`

## C1 positive: unconstrained running text vs `vx.timm()` (10,832 words)

| Measure | Saved Timm text | Reimplementation (mean of 20; min-max) | dev | gate .03 |
|---|---:|---:|---:|---|
| whole-text type share | 0.539 | 0.579 (0.559-0.600) | +0.040 | FAIL |
| token share | 0.111 | 0.081 (0.074-0.085) | -0.030 | FAIL |
| 300-word page type share | 0.677 | 0.653 (0.643-0.665) | -0.024 | pass |
| 860 random words type share | 0.725 | 0.724 (0.713-0.735) | -0.001 | pass |

Not gated: share of tokens in the ZL vocabulary 0.88 (header says 0.70); adjacent repeated words 681 (saved text 103).
**C1 FAILED.**

## C3 spread of a random 860-word draw of real running text

mean 0.784, sd 0.0142, 2.5-97.5%: 0.755-0.809

**Controls FAILED: label slots are not scored.**
