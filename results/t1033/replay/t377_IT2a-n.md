## T377: paragraph-end letter forms (voynich_20261028/data/IT2a-n.txt)

Excess at paragraph-final words against in-line use given the rest of the word; z against shuffling paragraph-final and in-line labels within each head (500 draws). Line-end vector as T375.

| Text | Paragraph-final tokens | Top excess glyphs (excess, z) | Top deficits | Forms | Same as line end: r, z |
|---|---:|---|---|---|---|
| Latin in the Voynich's lines | 665 | `m` +0.052 (-0.1), `s` +0.039 (-1.2), `t` +0.038 (0.6) | `n` -0.021 (-2.4), `g` -0.017 (0.0), `z` -0.017 (0.0) | — | +0.95, -0.4 |
| Latin, s planted as Z at paragraph ends | 665 | `Z` +0.108 (24.8), `m` +0.054 (0.0), `t` +0.040 (0.7) | `s` -0.084 (-14.4), `n` -0.020 (-2.4), `g` -0.016 (-0.3) | `Z` | -0.01, -32.0 |
| Voynich A+B | 594 | `y` +0.163 (3.6), `m` +0.088 (16.3), `n` +0.059 (1.9) | `l` -0.034 (-5.0), `r` -0.027 (-4.3), `o` -0.024 (-3.0) | `m` | +0.90, 8.8 |
| Voynich A | 175 | `y` +0.150 (2.2), `m` +0.113 (9.3), `n` +0.108 (1.3) | `l` -0.064 (-3.5), `o` -0.034 (-2.4), `d` -0.020 (-0.9) | `m` | +0.94, 3.3 |
| Voynich B | 391 | `y` +0.167 (3.2), `m` +0.073 (12.4), `n` +0.052 (1.6) | `l` -0.025 (-4.0), `r` -0.024 (-4.1), `o` -0.023 (-2.1) | `m` | +0.82, 7.5 |

- Latin, s planted as Z at paragraph ends: `Z` at paragraph ends replaces `s` +0.80, `m` +0.13, `n` +0.02; undo `Z` -> `s` on 104 words: used mid-line 0% as written, 77% after (other partners 3%)
- Voynich A+B: `m` at paragraph ends replaces `r` +0.04, `i` +0.00, `d` +0.00; undo `m` -> `r` on 73 words: used mid-line 55% as written, 81% after (other partners 11%)
- Voynich A: `m` at paragraph ends replaces `n` +0.02, `r` +0.01, `i` +0.00; undo `m` -> `n` on 30 words: used mid-line 50% as written, 30% after (other partners 14%)
- Voynich B: `m` at paragraph ends replaces `r` +0.08, `s` +0.01, `i` +0.00; undo `m` -> `r` on 43 words: used mid-line 49% as written, 79% after (other partners 9%)

- Rule, fixed before the run: a paragraph-end form is a glyph with excess >= 0.02 of paragraph-final tokens at z >= 5.0. Control: plain Latin shows none, and the planted Z is the only form and pairs with s. Voynich A+B: refuted if none; supported otherwise, described as line-end forms if the excess vectors correlate at z >= 3.0 and every form is also in line-end excess (>= 0.02), else as own forms. Pairings, undo checks, A and B rows are exploratory.
- Verdict: supported: paragraph-end forms m; same as line ends
