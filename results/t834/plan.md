# T834 plan: does a longer paragraph hold shorter words? (issue #437, seed Random(f'834:{label}'))

Frozen before any manuscript rho. `plan.sha256` holds the hash; `score` refuses if it differs.

## Question
Menzerath-Altmann: the bigger a construct, the shorter its parts. Test paragraph size (words) against mean word length (glyphs) in ZL3b and IT2a V0.

## Units
- Paragraph: a P-text locus starting at `@` or `*`, or the first P line of a page. Continuation lines (`+`, `=`) join it. Words are `[a-z]+` after `[a:b]` takes the first branch. Paragraphs with at least 10 words.
- x = words in the paragraph. y = mean glyph length of its words (`ch` and `sh` one glyph each).
- Stratum = `$I` section x `$L` language. Strata with fewer than 8 paragraphs are dropped (reader step prints what is dropped).

## Statistic
Within-stratum Spearman rho: x and y ranked inside each stratum (mid-ranks), centered, then pooled into one Pearson correlation. Null: permute x among paragraphs inside each stratum, 10,000 draws; p_neg = (1 + draws with rho_null <= rho) / 10,001, p_pos the upper tail. Bootstrap 95% interval over paragraphs (10,000 resamples, strata recomputed).
Restricted rho: the same, with y from each paragraph's lines without its first and last line (paragraphs with 3+ lines and 10+ words left), x still the full paragraph size.

## Rule (both readings must agree)
- supported: rho <= -.15 and p_neg <= .05, and restricted rho <= -.075 (coordinator's amendment), in both.
- reversed: rho >= +.15 and p_pos <= .05 in both.
- refuted: both bootstrap intervals inside (-.15, +.15).
- otherwise undecided (this includes a rho call without the restricted condition).

## Gates (1,000 copies, plants on stratum-permuted x, never on the real pairing)
| gate | bar |
|---|---|
| plant-short: each word of 2+ glyphs loses its last glyph with probability c x (rank fraction of x in stratum), c calibrated so the mean expected rho is -.20; called supported-by-rho (rho <= -.15, p_neg <= .05) | >= 800 of 1,000, per reading |
| plant-long: a glyph is added to each word with probability c x rank fraction, c calibrated to +.20; called reversed-by-rho | >= 800 of 1,000, per reading |
| scramble: stratum-permuted x, real y; any rho call | <= 70 of 1,000, per reading |
| swap: x -> -x flips rho exactly | exact |
The restricted-rho condition is not part of the gates (reported at score).

## Controls (before any manuscript rho)
- Latin Bible words cut into random paragraphs of 10-120 words (1,000 cuts): false rho calls <= 70 of 1,000.
- The 20 T795 Timm texts (glyph tokens) cut the same way (1,000 cuts, texts in rotation): false rho calls <= 70 of 1,000.
- Latin cut plus the plant-short (c calibrated on one cut to -.20): detected >= 800 of 1,000.
- Positive control: Dioscorides paragraphs (strata = book) and Apicius paragraphs (strata = book file), letters not glyphs, >= 10 words: at least one with rho <= -.15 and p_neg <= .05. If neither, control-failed, reported, rule not tuned. Both rhos are printed as info.

## Beside (no verdict)
Pages as units; words measured in letters rather than glyphs; language A and B alone.

## Not done
No decoding. No change to the bars after the gate or control files exist.
