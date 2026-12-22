## T377: paragraph-end letter forms (voynich_20261028/data/ZL3b-n.txt)

Excess at paragraph-final words against in-line use given the rest of the word; z against shuffling paragraph-final and in-line labels within each head (500 draws). Line-end vector as T375.

| Text | Paragraph-final tokens | Top excess glyphs (excess, z) | Top deficits | Forms | Same as line end: r, z |
|---|---:|---|---|---|---|
| Latin in the Voynich's lines | 627 | `m` +0.049 (1.9), `s` +0.039 (-0.5), `t` +0.024 (-0.3) | `b` -0.018 (-1.2), `g` -0.016 (-1.0), `z` -0.016 (-1.0) | — | +0.96, -0.3 |
| Latin, s planted as Z at paragraph ends | 627 | `Z` +0.108 (23.4), `m` +0.051 (1.9), `t` +0.025 (-0.3) | `s` -0.082 (-13.7), `b` -0.017 (-1.2), `g` -0.015 (1.0) | `Z` | -0.06, -33.8 |
| Voynich A+B | 559 | `y` +0.177 (3.4), `m` +0.077 (14.4), `n` +0.057 (1.4) | `o` -0.025 (-3.5), `l` -0.023 (-3.9), `r` -0.023 (-4.0) | `m` | +0.89, 8.0 |
| Voynich A | 164 | `y` +0.188 (2.3), `n` +0.097 (0.5), `m` +0.085 (9.3) | `l` -0.048 (-3.0), `o` -0.035 (-2.5), `r` -0.019 (-2.2) | `m` | +0.97, 3.9 |
| Voynich B | 366 | `y` +0.178 (3.0), `m` +0.069 (10.8), `n` +0.053 (1.3) | `o` -0.023 (-2.4), `k` -0.017 (-1.3), `e` -0.016 (-0.9) | `m` | +0.83, 6.7 |

- Latin, s planted as Z at paragraph ends: `Z` at paragraph ends replaces `s` +0.79, `m` +0.14, `t` +0.01; undo `Z` -> `s` on 94 words: used mid-line 0% as written, 78% after (other partners 3%)
- Voynich A+B: `m` at paragraph ends replaces `n` +0.04, `r` +0.03, `j` +0.00; undo `m` -> `n` on 64 words: used mid-line 52% as written, 41% after (other partners 11%)
- Voynich A: `m` at paragraph ends replaces `n` +0.09, `i` +0.01, `p` +0.00; undo `m` -> `n` on 25 words: used mid-line 44% as written, 36% after (other partners 12%)
- Voynich B: `m` at paragraph ends replaces `r` +0.11, `s` +0.01, `p` +0.00; undo `m` -> `r` on 39 words: used mid-line 46% as written, 77% after (other partners 6%)

- Rule, fixed before the run: a paragraph-end form is a glyph with excess >= 0.02 of paragraph-final tokens at z >= 5.0. Control: plain Latin shows none, and the planted Z is the only form and pairs with s. Voynich A+B: refuted if none; supported otherwise, described as line-end forms if the excess vectors correlate at z >= 3.0 and every form is also in line-end excess (>= 0.02), else as own forms. Pairings, undo checks, A and B rows are exploratory.
- Verdict: supported: paragraph-end forms m; same as line ends
