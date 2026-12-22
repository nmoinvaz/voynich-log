# T843 plan: paragraph size against word length, redesign of T834 (issue #446, seed Random(f'843:{label}'))

Frozen before any manuscript rho. `plan.sha256` holds the hash; `score` refuses if it differs, or if gates.csv, controls.csv or determinism.csv is missing or failed.
T834 (F927) was untestable: its pooled-rank rho had a null sd of .089, so its bars (800 detected, 70 false) were unreachable. No manuscript rho has been seen in T834 or here. All strata and draws are iterated in sorted order.

## Question and units (as T834)
Does a longer paragraph hold shorter words (Menzerath-Altmann)? ZL3b and IT2a V0. Paragraph = P-text locus starting at `@` or `*` (or the first P line of a page), continuation lines joined; words `[a-z]+`, `[a:b]` takes the first branch; at least 10 words. x = words in the paragraph, y = mean glyph length (`ch`, `sh` one glyph). Strata = `$I` section x `$L` language, strata with fewer than 8 paragraphs dropped (236 paragraphs in 6 strata in each reading). ZL3b and IT2a share the same paragraphs: "both readings" is a consistency check, not a replication.

## Statistic
rho_k = Spearman rho inside stratum k (mid-ranks). Combined rho = tanh( sum_k (n_k - 3) atanh(rho_k) / sum_k (n_k - 3) ).
Measured on permuted x only (t843_nullsd.py, logs/nullsd.log), null sd: pooled ranks .089, equal stratum weights .084, n-3 weights .067.
- Null: permute x inside each stratum, 10,000 draws; p_neg = (1 + draws with rho_null <= rho)/10,001, p_pos the upper tail.
- Interval: 95% percentile interval from 10,000 bootstrap resamples drawn inside each stratum (sizes fixed).
- Restricted rho: the same combination with y from each paragraph's lines without its first and last line (paragraphs with 3+ lines and 10+ words left), x the full paragraph size.

## Rule (both readings must agree)
- supported: rho <= -.15, p_neg <= .05, restricted rho <= -.075, in both.
- reversed: rho >= +.15 and p_pos <= .05 in both.
- refuted: both 95% intervals inside (-.20, +.20). (+-.15 is reachable only if |rho| < .02; +-.20 if |rho| < .07.)
- otherwise undecided.

## Gates (1,000 copies per reading; plants on stratum-permuted x; the restricted condition is not part of the gates)
| gate | bar |
|---|---|
| plant-short: each word of 2+ glyphs loses its last glyph with probability c x (rank fraction of x in stratum); c bisected on 30-copy means to a combined rho of -.30; called supported-by-rho (rho <= -.15 and p_neg <= .05) | >= 900 of 1,000 |
| plant-long: a glyph is added with probability c x rank fraction, +.30; called reversed-by-rho | >= 900 of 1,000 |
| scramble-supported: stratum-permuted x, real y, supported-by-rho | <= 30 of 1,000 |
| scramble-reversed: same, reversed-by-rho | <= 30 of 1,000 |
| refuted-reachable: 200 scrambled copies, 1,000 bootstrap draws each, interval inside (-.20, +.20) | >= 100 of 200 |
| swap: x -> -x flips rho | exact (|sum| < 1e-12) |
| determinism: gates and controls rerun under `python -I` with PYTHONHASHSEED=random | byte-identical CSVs |

## Controls (before any manuscript rho)
- Latin Bible words cut into random 10-120 word paragraphs (1,000 cuts), single stratum: supported-by-rho <= 30 and reversed-by-rho <= 30 of 1,000.
- The 20 T795 Timm texts (glyph tokens) cut the same way (1,000 cuts, texts in rotation): each direction <= 30 of 1,000.
- Latin cut plus plant-short (c calibrated on one cut to -.30): detected >= 900 of 1,000.
- Positive control: Dioscorides paragraphs (strata = book) and Apicius recipes (strata = file), letters, >= 10 words: at least one with rho <= -.15 and p_neg <= .05. Both printed as info. If neither, control-failed, rule not tuned.
Control tests use 1,000 null draws.

## Beside (no verdict)
Pages as units; letters instead of glyphs; language A and B alone.

## Not done
No decoding. No change to a bar after any gate or control file exists.
