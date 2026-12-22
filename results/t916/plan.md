# T916 plan: do lines carry a quota of word classes? (#519)

Seed `Random(f'916:{label}')`. Script `scripts/t916_quota.py`. Frozen before any manuscript R is computed.

## Hypothesis
A line holds a more even number of words of a given class than words dealt at random among the page's lines would give ("quota").

## Data
ZL3b-n and IT2a-n P-lines (T865 parse), A and B by page language. Lines of 7+ words, interior words only (3 to n-2). Pages as the parse gives them.

## Classes (glyph tokenizer, ch and sh single glyphs)
| class | rule |
|---|---|
| G | first glyph k, t, p or f, or the word starts cth, ckh, cph or cfh (the tokenizer reads those as c plus a bench letter, so the word prefix is tested) |
| Q | first glyph q |
| C | first glyph ch or sh |
| Y | last glyph y |
| N | last glyph n |
| L | last glyph l or r |

A word may belong to several classes. Each class is tested alone.

## Statistic
Per class and page, pi_p is the class share of that page's interior words. V = sum over lines of (c_l - n_l pi_p)^2, with c_l the class count and n_l the interior length. R = V / E0, E0 = sum over lines of n_l pi_p (1-pi_p)(N_p-n_l)/(N_p-1), the exact mean when class labels are exchanged among the page's interior slots with line lengths kept. R below 1 is even (quota), above 1 is clustered.

Null: 10,000 draws exchanging class labels among a page's interior slots. p_low = (1 + draws with V* <= V) / 10,001, p_high likewise. R interval: 10,000 page bootstraps of the ratio of page sums, 2.5% and 97.5% quantiles.

## Calls per class and reading (B)
| call | rule |
|---|---|
| quota | R <= .88 and p_low <= .0025 |
| clustered | R >= 1.12 and p_high <= .0025 (reported, not the hypothesis) |
| even | R interval lower end > .88 and not quota |
| undecided | otherwise |

## Verdict
* SUPPORTED if at least 3 of 6 classes are "quota" in both B readings.
* REFUTED if at least 5 of 6 classes are "even" or "clustered" in both B readings.
* CONTROL-FAILED if any B gate or any control fails.
* Otherwise UNDECIDED.
A is reported only. A's gates are information and outside the verdict. No bar changes after this plan is frozen.

## Gates (B cells; 1,000 copies per class and cell; plants on the line counts, never a manuscript R)
Plants deal a class's words within each page; each page keeps its class total and line lengths. Strengths are bisected on 8 copies (14 steps) to the target R.
| gate | plant | bar |
|---|---|---|
| 1 | quota plant, R .80 | called quota in >= 900 |
| 2 | re-dealt copy (random exchange) | called quota in <= 30, and called even in >= 800 |
| 3 | weak quota plant, R .93 | called quota in <= 200 |
| 4 | cluster plant, R 1.25 (half the lines of a page hold the class) | called clustered in >= 900 |
| 5 | block plant, R about 1.25 (a run of a third of the page's consecutive lines holds the class, a slow page-register drift) | called quota in <= 30 |
A-cell gates use the same bars and are listed as info.

## Controls
* 190 Bible stretches (19 languages x 2 sizes x 5 positions) wrapped to ZL3b's A or B line-length counts, 400-word pages. Classes: for each of the six slots the first-letter or last-letter set whose share is nearest the manuscript margin share of that cell kind (B .06 .21 .26 .47 .17 .29; A .12 .12 .30 .34 .14 .36), one letter set per slot, no reuse. 2,000 draws, 1,000 bootstraps. Per class: "quota" calls <= 9 of 190, and "quota" calls on 10 re-dealt copies per stretch <= 30 of 1,900.
* `python -I` rerun of the gate and control outputs byte-identical.
* Beside, no verdict: Timm texts, Naibbe, Dante verse.

## Beside (no verdict)
Per-class R, p and interval for all four cells; the six classes pooled as one statistic; paragraph-first lines removed (ZL '@' marks; the parse has no hand or quire labels, so hands are not run).

## Caveats
Classes correlate across words, so the six calls are not independent. The exchange keeps each page's share and each line's length. Lines under 7 words are dropped.
