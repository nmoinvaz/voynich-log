# T848 plan: does the Voynich follow Zipf's law of abbreviation?

Issue #451, runner macmini, seed `Random(f'848:{label}')`. Frozen before any run; `plan.sha256` holds the hash and `score` refuses if it changed.

## Hypothesis and units

Frequent word types are shorter than rare ones. Cells: ZL3b and IT2a times Currier A and B. Words: paragraph-text lines (types `P*`), V0 reading, `[a-z]+` after resolving `[a:b]` to the first branch, language from the page header `$L=`. A type is a word with at least 3 tokens in the cell. x = type count (same ranks as log count), y = glyph length (`ch` and `sh` one glyph).

## Statistic

Spearman rho(x, y) over a cell's types, mid-ranks on both. Null: permute y among the types, 10,000 draws. p_neg = (1 + #{null <= rho + 1e-12}) / (D + 1); p_pos likewise. Interval: 95% percentile bootstrap over types (multinomial resample, 10,000 draws). The null sd of each cell is printed first (`nullsd.csv`, from permuting the real lengths; it never computes the real rho).

## Rule

A cell is called supported if rho <= -.15 and p_neg <= .05; reversed if rho >= +.15 and p_pos <= .05; refuted if its interval lies inside (-.15, +.15); otherwise undecided. The finding is supported if all four cells are supported, reversed if all four are reversed (logged as refuted, direction stated: frequent types longer), refuted if every interval lies inside (-.15, +.15), otherwise undecided.

## Gates (1,000 copies per cell, all on length-permuted types, never the real pairing; each copy tested with 10,000 null draws)

| gate | bar |
|---|---|
| plant-law | called supported in >= 900 |
| plant-reverse | called reversed in >= 900 |
| scramble | <= 30 supported calls and <= 30 reversed calls |
| refuted-reachable | 200 scrambled copies, 1,000 bootstrap draws, interval inside (-.15, +.15) in >= 160 |
| swap | y to -y flips rho exactly and swaps p_neg and p_pos |
| determinism | rerun of gates and controls under `python -I` with a random hash seed gives byte-identical CSVs |

Plant (fixed here): f = mid-rank of the type count divided by n. Each glyph of a type is dropped with probability min(1, c f) (length floor 1) for plant-law, and followed by an extra glyph with probability min(1, c f) for plant-reverse. The same uniforms serve every c (monotone). c is bisected in [0, 3] with 24 steps on the mean rho of 30 permuted copies to -.25 (law) and +.25 (reverse). If the target is not reached at c = 3, the gate fails.

## Controls (before any Voynich rho; 1,000 null draws per test)

Natural Bible stretches, 19 languages by 5 stretches at A size (11,200 tokens) and B size (23,000), 190 in all. T441c lists 16 languages (Latin, German, Italian, French, Spanish, English, Portuguese, Dutch, Czech, Polish, Finnish, Hungarian, Romanian, Swedish, Croatian, Lithuanian), which gives 160 stretches. The issue's 190 needs 19, so I add the first three full Bibles of `dl/bible-corpus/bibles` in alphabetical order that T441c does not use, skipping Amharic (syllabary) and Arabic (unvocalized): Afrikaans, Albanian, Bulgarian. Stretches start at fractions .05, .25, .45, .65, .85 of the text, as in T441c. Words are runs of letters, lowercased; Latin has j to i and v to u. Length is the number of letters.

| control | bar |
|---|---|
| natural stretches called supported (rho <= -.15, p_neg <= .05) | >= 180 of 190, else control-failed |
| the same stretches with lengths permuted among types, 10 draws each (1,900) | <= 57 supported calls and <= 57 reversed calls (30 per 1,000, scaled) |
| the permuted stretches with the reverse plant, 1,000 copies (copy j uses stretch j mod 190, c calibrated per stretch to +.25) | called reversed in >= 900 |

## Beside (no verdict)

Per Voynich cell: rho over all types with at least 3 tokens (the statistic), rho over types below the 50 commonest (T441d's content-word rho), token-level rho (each token paired with its type count, mid-ranks), and rho with letters instead of glyphs. Against these: the min, mean and max of the same two type-level rhos over the Bible stretches at the cell's size; the stored Naibbe Pliny ciphertext (`naibbe_ciphertext.txt`, glyph lengths, stretches at both sizes where they fit); the 20 Timm texts (`results/t795/texts`). No claim of separation from any mechanism.

## Files

`scripts/t848_brevity.py` (steps: reader, nullsd, gates [k/n], controls [k/n], merge, score), outputs in `results/t848/`.
