# T864: conditional glyph entropy against context order (exploratory record)

**Exploratory, no verdict.** The A curves were seen in the pilot before any rule was fixed, so nothing here is a test: no gate, bar or p. In all four Voynich cells h_n bottoms out at order 2. Every one of the 76 Bible stretches bottoms out at order 3 or 4.

Issue #467. `scripts/t864_pilot_h.py` is the pilot exactly as run before filing (byte-identical; its path to the helper module is the author's worktree path). `scripts/t864_curves.py` runs the same estimator on every text; `scripts/t864_graph.py` draws `curves.svg`.

Estimator: glyph stream of P-lines, ch and sh one glyph, a space symbol after every word (Bibles: letters); leave-one-out interpolated order-n model with k = 1 (the token's own count is removed at every order); h_n for n = 0..6 in bits per glyph.

## Per text, medians of h_n (space stream)

| group | texts | h0 | h1 | h2 | h3 | h4 | h5 | h6 | min order | h2 - h3 (min / median / max) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Voynich A (ZL3b, IT2a) | 2 | 3.915 | 2.350 | 2.155 | 2.259 | 2.482 | 2.777 | 3.082 | 2, 2 | -.105 / -.104 / -.103 |
| Voynich B (ZL3b, IT2a) | 2 | 3.869 | 2.113 | 1.890 | 1.928 | 2.046 | 2.235 | 2.468 | 2, 2 | -.039 / -.038 / -.037 |
| Bible A size | 38 | 4.103 | 3.242 | 2.595 | 2.158 | 2.112 | 2.233 | 2.411 | 3 (9), 4 (29) | +.349 / +.401 / +.525 |
| Bible B size | 38 | 4.106 | 3.243 | 2.583 | 2.110 | 1.975 | 2.043 | 2.204 | 3 (1), 4 (37) | +.397 / +.469 / +.575 |
| Timm | 20 | 3.748 | 2.202 | 2.001 | 1.970 | 2.019 | 2.182 | 2.440 | 3 (20) | +.025 / +.034 / +.040 |
| Naibbe ciphertext | 1 | 3.886 | 2.172 | 1.899 | 1.854 | 1.877 | 1.997 | 2.198 | 3 | +.046 |

Per-cell values are in `curves.csv`, the groups in `summary.csv`.

## Without the word-boundary space

| group | min order | h2 - h3 (min / median / max) |
|---|---|---|
| Voynich (4 cells) | 2 in all | -.165 / -.118 / -.070 |
| Bible A size | 3 (34), 4 (4) | +.081 / +.251 / +.364 |
| Bible B size | 3 (13), 4 (25) | +.184 / +.340 / +.436 |
| Timm | 2 in all 20 | -.039 / -.030 / -.024 |
| Naibbe | 2 | -.005 |

## What it shows, and what it doesn't

- Same direction in both readings and both sections: the next Voynich glyph gains nothing from a third preceding glyph, with or without the space symbol. B is closer to zero than A.
- Timm's generator and the Naibbe ciphertext sit between the Voynich and the Bibles: order 3 helps by a few hundredths of a bit with the space, and not without it.
- Not matched for glyph count or alphabet: the Bible stretches are cut by 11,200 and 23,000 words, so they have about the Voynich's glyph counts, but the alphabet sizes differ between the Bibles and the Voynich. The curve at orders 3 and up depends on both.
- The A result was seen before any rule, so the A cells cannot back a confirmatory finding; B was run only here, and it follows A.

## Checks

| check | result |
|---|---|
| pilot output equals the values sent to the coordinator | yes (h_0..6 ZL3b-A 3.914 2.35 2.16 2.265 2.484 2.777 3.081; IT2a-A 3.916 2.349 2.15 2.253 2.479 2.776 3.083) |
| rerun under `python -I` with a random hash seed | byte-identical (pilot output, curves part 0/4), `determinism.csv` |
