# T859 plan: does word length follow context surprisal beyond frequency?

Issue #462, runner macmini, seed `Random(f'859:{label}')`. Frozen after the null sd print and before any gate, control or manuscript number; `plan.sha256` holds the hash and `score` refuses if it changed.

## Hypothesis and units

Piantadosi (2011): a word's length tracks its mean context surprisal beyond its frequency. Cells: ZL3b and IT2a times Currier A and B. Words: paragraph-text lines (types `P*`), V0 reading, `[a-z]+` after resolving `[a:b]` to the first branch, language from the page header `$L=`. Types: words with at least 5 tokens in the cell (ZL3b A 323, B 602; IT2a A 325, B 616, as the issue says). Length y: glyphs, `ch` and `sh` one glyph.

## Statistic

U(w) = -log2 c(w)/N. I(w) = mean over the type's tokens of -log2 p(w | previous word), p = (c(prev,w) - 1 + c(w)/N) / (c(prev) - 1 + 1), where c(prev) counts the tokens whose previous word is prev, each token's own pair left out; a line's first word takes a line-start marker as previous word. rho_c = Spearman partial correlation of y with I given U, from the three mid-rank Spearman rhos.

## Test, interval and rule

- p_pos: one-sided permutation p, permuting y among the types, 10,000 draws, p = (1 + #{null >= rho_c}) / 10,001; p_neg likewise.
- Interval: 95% percentile bootstrap, 10,000 draws. Each draw resamples the cell's tokens (multinomial weights over tokens, each token carrying its previous word; the leave-one-out counts subtract the token's own weight) to get U and I per type, then resamples types with replacement. Types are fixed at the real cell's set; a type with no resampled token keeps its real U and I.
- Cell call: supported if rho_c > 0 and p_pos <= .0025; reversed if rho_c < 0 and p_neg <= .0025; refuted if the 97.5% upper bound is below +.20; otherwise undecided.
- Finding: supported if all four cells are supported; refuted if every cell is reversed or refuted (direction stated, "longer words carry less information", when all four are reversed); otherwise undecided.

### Changes to the issue's bars, made after the null sd print (nullsd.csv) and before any gate

| item | issue | plan | reason (nullsd.csv) |
|---|---|---|---|
| p of the supported call | one-sided bootstrap p | permutation p, same .0025 | the first print had the token bootstrap sd at .025 to .039, below the permutation null sd (.040 to .056). A bootstrap p would call 2 to 5% of scrambled copies supported, over the scramble bar of 3%. The bootstrap resamples I and U but not the pairing of length with type. |
| refuted bound | upper bound under +.05 | upper bound under +.20 | the interval sd is .048 (B) and .068 (A), so a bound under +.05 needs rho_c below about -.04 (A -.08) and cannot be met by a plant just above 0. With +.20 the plant at 0 is expected found in about 88% (A) and 98% (B). |

The interval's bootstrap includes the type resample, so its sd (.048 to .068) is a little over the permutation null sd (.040 to .056).

## Gates (all on the real token sequences with only type lengths relabeled, never the real pairing)

Null sd first: `nullsd.csv` (permutation null sd and the double-bootstrap sd on 20 scrambled copies; bar_rho is the 99.75% permutation quantile, target_rho = bar_rho + 2 null sd). Each gate copy is tested with 10,000 permutation draws; the refuted gate also uses 1,000 bootstrap draws.

| gate | bar |
|---|---|
| plant-law | 1,000 copies, called supported in >= 900 |
| plant-reverse | 1,000 copies, called reversed in >= 900 |
| scramble | 1,000 copies, <= 30 supported calls and <= 30 reversed calls |
| refuted-reachable | 200 copies at a plant with mean rho_c 0, upper bound under +.20 in >= 160 |
| swap | y to -y flips rho_c exactly and swaps p_pos and p_neg |
| determinism | rerun of one gate cell and one control part under `python -I` with a random hash seed gives byte-identical CSVs |

Plant (fixed here): with the real lengths permuted among types and z standard normal per type, key = sqrt(1-m) z + sign sqrt(m) e, where e is the part of rank(I) orthogonal to rank(U), scaled to unit variance. The permuted lengths are sorted onto the key's order, so the length multiset is unchanged. m is bisected in [0, 1] (24 steps) on the mean rho_c of 30 copies (same z for every m), to +target_rho (law), -target_rho (reverse) or 0 (refuted gate). If the target is not reached at m = 1, the gate fails.

## Controls (before any manuscript number)

190 natural Bible stretches, T848's set: 19 languages (T441c's 16 plus Afrikaans, Albanian, Bulgarian) by 5 stretches (starts at .05, .25, .45, .65, .85 of the text) at A size (11,200 tokens) and B size (23,000). Words are letter runs, lowercased; Latin j to i, v to u; length is letters; each verse is a line (its first word follows the line-start marker). Types again need 5 tokens.

| control | bar |
|---|---|
| natural stretches called supported (rho_c > 0, p_pos <= .0025) | >= 152 of 190 (80%), else control-failed |
| the same stretches with lengths permuted among types, 10 copies each (1,900) | <= 57 supported and <= 57 reversed |
| the permuted stretches with the reverse plant, 1,000 copies (copy j uses stretch j mod 190; m calibrated per stretch to -(bar + 2 null sd) of that stretch) | called reversed in >= 900 |

A failed gate or control is reported before scoring and the Voynich is not scored.

## Beside (no verdict)

- Per Voynich cell: rho_c with the previous word's last glyph as the only context (the coordinator's F923 caveat), its p and upper bound; the Spearman rhos of length with U and with I and of I with U.
- Against these: min, mean and max of rho_c (word context and last-glyph context) over the Bible stretches at the cell's size (last-letter context), the 20 Timm texts (`results/t795/texts`, a line per line, stretches at both sizes) and the Naibbe ciphertext (`naibbe_ciphertext.txt`, stretches at both sizes where they fit). Local reuse (F527) is a known confound that Timm and Naibbe may share. No claim of separation from any mechanism.

## Files

`scripts/t859_surprisal.py` (steps: reader, nullsd, gates [cell index], controls [k/n], merge, score), outputs in `results/t859/`.

## Amendment 1 (coordinator, before any gate result and any Voynich number)

After the controls, the refuted bound (+.20) is compared with the median rho_c of the 190 Bible stretches (`controls.csv`, row `bible-median-rho_c`). If that median is under .20, a refuted call would put natural text inside the refuted band, so refuted is not available and the finding can only be supported or undecided. The README states the Bible median beside the bound. `merge` writes the row and `score` applies it; the gates started before this edit and do not use it.
