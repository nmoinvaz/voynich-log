## T377: paragraph-end letter forms (voynich_20261028/data/ZL3b-n.txt)

Excess at paragraph-final words against in-line use given the rest of the word; z against shuffling paragraph-final and in-line labels within each head (3 draws). Line-end vector as T375.

| Text | Paragraph-final tokens | Top excess glyphs (excess, z) | Top deficits | Forms | Same as line end: r, z |
|---|---:|---|---|---|---|
| Latin in the Voynich's lines | 627 | `m` +0.049 (19.7), `s` +0.039 (-0.4), `t` +0.024 (-0.4) | `b` -0.018 (-4.9), `g` -0.016 (-1.4), `z` -0.016 (-1.4) | `m` | +0.96, 0.4 |
| Latin, s planted as Z at paragraph ends | 627 | `Z` +0.108 (18.6), `m` +0.051 (2.0), `t` +0.025 (0.2) | `s` -0.082 (-15.7), `b` -0.017 (-1.3), `g` -0.015 (1.1) | `Z` | -0.06, -25.2 |
| Voynich A+B | 559 | `y` +0.177 (6.5), `m` +0.077 (29.5), `n` +0.057 (1.7) | `o` -0.025 (-3.8), `l` -0.023 (-5.6), `r` -0.023 (-13.6) | `m` `y` | +0.89, 27.7 |
| Voynich A | 164 | `y` +0.188 (3.9), `n` +0.097 (3.6), `m` +0.085 (7.7) | `l` -0.048 (-3.7), `o` -0.035 (-7.0), `r` -0.019 (-1.5) | `m` | +0.97, 4.2 |
| Voynich B | 366 | `y` +0.178 (3.1), `m` +0.069 (32.6), `n` +0.053 (4.3) | `o` -0.023 (-2.4), `k` -0.017 (-0.7), `e` -0.016 (0.0) | `m` | +0.83, 11.5 |

- Latin in the Voynich's lines: `m` at paragraph ends replaces `e` +0.03, `d` +0.02, `t` +0.01; undo `m` -> `e` on 115 words: used mid-line 91% as written, 21% after (other partners 4%)
- Latin, s planted as Z at paragraph ends: `Z` at paragraph ends replaces `s` +0.79, `m` +0.14, `t` +0.01; undo `Z` -> `s` on 94 words: used mid-line 0% as written, 78% after (other partners 3%)
- Voynich A+B: `m` at paragraph ends replaces `n` +0.04, `r` +0.03, `j` +0.00; undo `m` -> `n` on 64 words: used mid-line 52% as written, 41% after (other partners 11%)
- Voynich A+B: `y` at paragraph ends replaces `l` +0.06, `b` +0.00, `i` +0.00; undo `y` -> `l` on 326 words: used mid-line 76% as written, 19% after (other partners 6%)
- Voynich A: `m` at paragraph ends replaces `n` +0.09, `i` +0.01, `p` +0.00; undo `m` -> `n` on 25 words: used mid-line 44% as written, 36% after (other partners 12%)
- Voynich B: `m` at paragraph ends replaces `r` +0.11, `s` +0.01, `p` +0.00; undo `m` -> `r` on 39 words: used mid-line 46% as written, 77% after (other partners 6%)

- Rule, fixed before the run: a paragraph-end form is a glyph with excess >= 0.02 of paragraph-final tokens at z >= 5.0. Control: plain Latin shows none, and the planted Z is the only form and pairs with s. Voynich A+B: refuted if none; supported otherwise, described as line-end forms if the excess vectors correlate at z >= 3.0 and every form is also in line-end excess (>= 0.02), else as own forms. Pairings, undo checks, A and B rows are exploratory.
- Verdict: control-failed: the planted Z is not found and paired with s, or plain Latin shows a form
