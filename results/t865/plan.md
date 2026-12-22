# T865 plan (frozen before any gate, control or observed delta)

Issue #469, script `scripts/t865_alternation.py`, seed `Random(f"865:{label}")`.

## Reading

P-lines of ZL3b-n and IT2a-n, by page language A or B (`$L=`). The drawing-gap marks `<->` and `<~>` are word spaces, never deleted (F949, F951). Other `<...>` marks are deleted, `[a:b]` takes the first branch, `{x}` keeps x, commas are spaces. Tokens that are not `[a-z]+` are dropped. A page is a folio id; a line is a locus. `reader.csv` holds the counts, printed before any statistic.

## Statistic

Type counts are taken over the whole cell (reading by language). z is the mid-rank of the token's type count over all tokens of the cell, minus its mean; s2 is the variance of z over tokens.
rho_adj = (sum over adjacent in-line pairs of z_i z_(i+1)) / (pairs x s2). This is the Pearson correlation across pairs of the mid-ranks, up to the difference between pair-end and token moments.
Null: words move among the slots of their page, line breaks kept as slots. Its mean is exact: per page, pairs x (S^2 - Q) / (n (n - 1)) with S the page sum of z and Q the page sum of z^2. delta = rho_adj minus that mean. The gates print a check of the formula against 10,000 simulated shuffles (|z| <= 3.5).

## Test

- Call p: one-sided permutation p from 10,000 within-page shuffles, p_neg = (1 + #(null <= delta)) / 10,001, p_pos likewise. The same null serves every reordering of the same cell, so plants and scrambles reuse it.
- Interval: page bootstrap, 10,000 draws (pages resampled with replacement; z, s2 and the type counts kept from the cell). Lower bound: its 2.5% quantile.
- Cell call, in this order: supported if delta < 0, p_neg <= .0025 and delta <= -.05; reversed if delta > 0 and p_pos <= .0025; refuted if the lower bound is above -.05; otherwise undecided.
- Finding: supported if all four cells are supported; refuted if every cell is reversed or refuted; otherwise undecided. Refuted is available only if the median delta of the 190 Bible stretches is at or below -.05; if not, only supported or undecided.

## Change to the issue's rule (after the null sd print, before any gate)

| issue | here | reason |
|---|---|---|
| refuted if the 97.5% lower bound of delta is above -.02 | above -.05 | page-bootstrap sd .0099 (A) and .0067 (B) match the permutation sd; a scramble then clears -.02 in about 52% of copies in A (85% in B), under the gate's 80%. -.05 is the supported bar, so refuted means the interval excludes it. Accepted by the coordinator before any gate. |

## Null sd (`nullsd.csv`)

Permutation sd .0098 (IT2a-A), .0068 (IT2a-B), .0099 (ZL3b-A), .0067 (ZL3b-B); bootstrap sd on 20 scrambled copies x 1,000 draws .0099, .0067, .0098, .0066. The supported bar is -.05 (p bar .0025 is 2.8 sd, about .028). Plant target = bar + 2 permutation sd: .0696, .0635, .0699, .0635.

## Gates (per cell, real tokens, only the order inside each page redrawn)

1. Null-mean check as above.
2. plant-alternate: within each page, tokens are matched by rank to slots keyed sqrt(1-m) g + sqrt(m) u, u = +1 at even in-line positions and -1 at odd; m bisected (24 steps, mean of 30 copies with common g) to delta = -target. Called supported in >= 900 of 1,000.
3. plant-same: u = a random sign per line; delta = +target. Called reversed in >= 900 of 1,000.
4. Scramble: 1,000 within-page shuffles; false supported <= 30 and false reversed <= 30.
5. Refuted band reachable: 200 scrambles with a 1,000-draw bootstrap; called refuted in >= 160.
6. Swap exact: each plant keeps the multiset of z per page (checked on 10 copies per kind); line lengths are kept by construction.
7. python -I with a random hash seed, byte-identical (one gate cell and one controls part).

## Controls (Bible stretches, T848's set: 19 languages x 5 x two sizes, 190)

Verses are lines. Pseudo-pages of 400 consecutive words stand in for pages; a verse that crosses a pseudo-page boundary is cut there. Per stretch: delta on the real order, null of 2,000 within-page shuffles, same call rule (no interval is needed for supported or reversed).
- natural stretches called supported >= 152 of 190;
- 10 scrambles per stretch: false supported <= 57 and false reversed <= 57 of 1,900;
- plant-alternate on 10 stretches (picked by `Random("865:plantpick")`), 100 copies each, found called supported in >= 900 of 1,000;
- the median natural delta is printed beside the -.05 bound (info row).
A failed gate or control is reported before scoring and the Voynich is not scored.

## Beside (no verdict)

Timm's 20 texts and the Naibbe ciphertext, same statistic with 400-word pseudo-pages; delta with the rank taken inside each glyph-length class (F923, F076); delta over the first and second word of each line only.

## Files

`reader.csv`, `nullsd.csv`, `gates_*.csv`, `gates.csv`, `controls_part*.csv`, `controls_stretches.csv`, `controls.csv`, `determinism.csv`, `scores.csv`, `beside.csv`, `README.md`.
