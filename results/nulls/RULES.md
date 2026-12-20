# Null screen: fixed rules (written before each test runs)

Written 2026-12-19 22:55 PST, before any test below was run. Anything decided after a result is labeled exploratory in PROGRESS.md.

## Shared definitions

- Texts. Voynich A and B: ZL, `T.build(T.zl_lines(repo), lang, T.headers(repo))`. Latin: `T.latin(P[lang], T.pliny(dl, range(20, 28)), 0 for A / 60000 for B)` (Pliny poured into the Voynich layout). T331 model: `t331_edge_chained.generate` at the T331 settings (German window hybrid, T241 beta/gamma/sigma, T250 lam/phi, mu 1, copy True), seed 7, per layout, via `as_paras`. It has no nulls by construction.
- Word = glyph tuple. F(w) = first glyph, L(w) = last glyph. Mid-line token: position k with 1 <= k <= n-2 in a line of n words (both neighbors in the same line).
- Cross-fitting: paragraphs split by index parity into two folds. Every table used to score a token comes from the other fold.
- Junction tables (per fold): adjacent in-line pairs (k, k+1). Left table: pairs whose second word is mid-line; gives P(x | F = f) and marginal P(x) over x = L(first word). Right table: pairs whose first word is mid-line; gives P(y | L = l) and marginal P(y) over y = F(second word). Bridge uses the right table's P(y | L = x) and P(y). Smoothing +0.5 per cell.
- Per-type link ratio rho, for each side s in {left, right, bridge} of a type t, over its mid-line tokens i:
  - left: x_i = L(prev), score_i = log2 P(x_i | F(t)) / P(x_i). h_link_i = sum_x P(x | F(t)) score(x); h_unl_i = sum_x P(x) score(x).
  - right: y_i = F(next), score_i = log2 P(y_i | L(t)) / P(y_i); h over y as above with L(t).
  - bridge: x = L(prev), y_i = F(next), score_i = log2 P(y_i | x) / P(y_i); h over y given x.
  - rho = (sum obs - sum h_unl) / (sum h_link - sum h_unl): 1 = linked like an average adjacent pair, 0 = unlinked. se(rho) = sqrt(sum var_unl) / (sum h_link - sum h_unl), var_unl the per-token variance of the score under the unlinked hypothesis.
- Planted nulls (positive controls). Null list: 4 types drawn with seed 4242 from the layout's Voynich types with 5-15 tokens and 4-6 glyphs (fixed before running). Post-hoc insertion ("scenario a"): m = round(r N / (1 - r)) nulls placed in distinct in-line gaps (between two words of a line, never before the first or after the last word), chosen uniformly; the null type drawn uniformly from the list. Rates r in {1, 3, 5, 10}%; 3% also with two more seeds. Written-on-the-fly insertion ("scenario b", T331 only): while generating, before each content word that is not first in its line, with probability r/(1-r) the scribe writes a null from the list first (no fitting of the null), and the next content word is then fitted to the null's last glyph by the model's own junction weight. r = 5%. Null list for T331: 4 Voynich types of that layout (same draw rule) that occur at most 3 times in the no-null T331 output.

## N1. Junction transparency (post-hoc null words)

Prediction: a null word inserted into an already edge-fitted line leaves the junction running through it (bridge L(prev) -> F(next) linked, rho_B near 1) while its own edges are unlinked (rho_L, rho_R near 0). A content word: rho_L, rho_R near 1, rho_B near 0 (T327: word i -> i+2 L->F MI z about 0 in A and B). Nulls written and fitted like content (scenario c) are invisible to N1, and nulls written on the fly with the next word fitted to them (scenario b) give rho_R near 1 and rho_B near 0, so N1 is blind to them too.

- Testable type: at least 20 mid-line tokens and se <= 0.2 on all three sides.
- Flag: rho_B >= 0.5 and z_B = rho_B / se_B >= 3 and rho_L <= 0.3 and rho_R <= 0.3.
- Falsifier: zero flagged types in the Voynich while the positive control passes, which rules out post-hoc null word types at the detected token counts.
- Positive control passes if all 4 planted types are flagged at r = 5% in A and in B (8 of 8). Detection by rate and per-type token count is reported.
- Negative controls pass if T331 A, T331 B, Latin A, Latin B, and the non-planted types of each planted Voynich text each have at most 1 flagged type.
- Voynich verdict: supported if a layout has 2 or more flagged types; refuted (at the detection limit) if both layouts have at most 1 and controls pass; control-failed otherwise.

## N2. Unlinked on the left and constant rate (nulls written on the fly)

Prediction: a null written from a fixed list at random places, whether or not the next word is fitted to it, is not chosen to fit the word before it (rho_L near 0) and keeps a constant rate across pages (page counts binomial, no page style). Voynich content types drift with page style (T253, T279).

- Page dispersion D(t) = Pearson chi2 / (P - 1) of the type's counts over the P pages with at least 20 tokens, expected count n_t N_p / N (all positions).
- Testable type: at least 50 tokens on those pages, at least 20 mid-line tokens, se_L <= 0.15.
- Flags: left-unlinked if rho_L <= 0.3; constant-rate if D <= 1.5; null-like if both.
- Positive control passes if all 4 planted types are null-like in Voynich A and B with post-hoc insertion at r = 5% (8 of 8) and in T331 A and B with on-the-fly insertion at r = 5% (8 of 8).
- Negative controls pass if T331 A, T331 B (no nulls), Latin A, Latin B, and non-planted types of the planted texts each have at most 1 null-like type.
- Voynich verdict: as N1 (2 or more null-like types in a layout = supported).
- Known confound (stated in advance): a plaintext unit with a single fixed spelling (no homophones to fit) is also left-unlinked and, if it is a function word, near constant rate. The T331 negative control measures how often that happens in a verbose cipher.

## N3. Null glyph prefixed to words (in-line)

Prediction: if glyph g is a null prefix glued onto an already fitted word after fitting, the previous word's last glyph was chosen for the word without g: x = L(prev) follows P(x | F = F(rest)), not P(x | F = g). If g is part of a word fitted as a whole, x follows P(x | F = g).

- Tokens: mid-line or line-final words w (k >= 1, previous word in the same line), w[0] = g, len(w) >= 2, and rest = w[1:] occurs at least 2 times as a whole word at positions k >= 1 in that layout.
- Candidate g: every glyph with at least 100 such tokens in the layout.
- Score per token: d(x) = log2 P(x | F(rest)) - log2 P(x | g), tables from the left table of the other fold (all pairs with k >= 1 for the second word). psi = (sum obs - sum h_fit) / (sum h_null - sum h_fit), h_fit = E[d] under P(x | g), h_null = E[d] under P(x | F(rest)). psi 0 = fitted with g, 1 = g transparent. se from the variance under P(x | g).
- Testable g: se(psi) <= 0.2 and h_null - h_fit summed is positive.
- Flag: psi >= 0.5.
- Positive control per g: g glued onto the same number of random in-line words (k >= 1, w[0] != g, rest must satisfy the same existence rule) of the real Voynich layout; passes if psi >= 0.5 with se <= 0.2 (flagged).
- Negative controls: T331 and Latin with the same g list (where g has 100 tokens there): pass if at most 1 flagged g per text.
- Voynich verdict per g: flagged = transparent (null-like prefix) only if its own positive control passed; else not interpretable for that g.

## Parallelism and preservation

At most 2 of my processes at once. Failed results are kept under new names.

## Outcome of N1/N2 (23:00) and the reason for a variant

N1 positive control FAILED (A 0/4 planted types flagged at 5%, B 4/4). N2 positive control FAILED (A 0/4, B 2/4; T331 on-the-fly A 0/4, B 2/4). Negative controls passed (0 flags in every unplanted text). Cause: the per-side se gate (se <= .2 on each of three sides, .15 for N2) leaves only 2 testable types in Voynich A, and the planted types in A have se .2-.3 per side. The rho values themselves behave as predicted (posthoc plants rho_B about 1, rho_L and rho_R about 0; on-the-fly plants rho_R about 1, rho_L and rho_B about 0). Voynich values from N1/N2 are not interpreted. Results kept in n1n2.jsonl / n1n2.md.

## N1b / N2b variant (written 23:05, before running)

Reason: use all the evidence of the three sides in one exact likelihood ratio per type instead of gating each side. New planting seeds (11, 12, 13) and a new T331 seed (8) so the variant is not checked on texts it was designed after.

- Per mid-line token of type t, with cross-fitted tables (left table: P(x | F) and P(x); right table: P(y | L); all-pairs table: P(y | x)), x = L(prev), y = F(next), natural logs:
  - content: ln P(x | F(t)) + ln P(y | L(t))
  - post-hoc null (scenario a): ln P(x) + ln P(y | x)
  - on-the-fly null (scenario b): ln P(x) + ln P(y | L(t))
- Lambda_a(t) = sum over tokens of (null_a - content); Lambda_b(t) = sum of (null_b - content) = sum ln P(x) / P(x | F(t)).
- N1b flag: at least 10 mid-line tokens and Lambda_a >= 10.
- N2b flag: at least 10 mid-line tokens, Lambda_b >= 5, at least 50 tokens on pages with 20+ tokens, and D <= 1.5.
- Mixture (both scenarios): over all types with at least one mid-line token, maximize sum_t ln(pi e^{null_t} + (1 - pi) e^{content_t}) over pi on a grid 0..0.3 step .0005; report the token share sum_t n_t posterior_t / N at the maximum, with a profile-likelihood 95% interval (drop 1.92).
- Positive controls: Voynich A and B with post-hoc nulls (4-type list) at 1, 3 and 5%, seeds 11-13; and a 40-type list (same draw rule, 40 types, or all eligible if fewer) at 3%, seed 11. T331 on-the-fly at 5% nominal, seeds 7 and 8.
  - N1b passes if at 5% at least 11 of 12 planted types are flagged per layout (3 seeds x 4).
  - N2b passes if T331 on-the-fly flags at least 7 of 8 planted types per layout (2 seeds), and the 5% Voynich plants flag at least 11 of 12 per layout.
  - Mixture passes if the token-share estimate is within [0.5x, 2x] of the planted null share for every 3% and 5% plant (4-type and 40-type), and at most 0.5% for T331 base A and B.
- Negative controls: T331 base A/B (seeds 7, 8), Latin A/B, non-planted types in planted texts: at most 1 flagged type per text (N1b and N2b).
- Voynich verdicts as before: 2 or more flagged types in a layout = supported; 0-1 with controls passing = no null word types above the detection limit; mixture share reported with its interval, interpretable only if the mixture control passes.

Clock note: the times written above (23:00, 23:05) were estimates; the real clock was about 22:53. Order of writing and running is as stated.

## Outcome of N1b / N2b (22:56)

- N1b positive control PASSED: 5% plants 12/12 in A and 12/12 in B (3%: A 11/12, B 12/12; 1%: A 5/12, B 12/12; 40-type list at 3%: A 2/40, B 6/40).
- N1b negative control FAILED: Latin A 2 flags (ad, radix), Latin B 3 (quod, radix, semen). T331 A 1 and 1 (y), T331 B 0 and 0, non-planted types in plants 0. Cause seen in the table: Lambda_a sums three sides, and one side alone can carry it (radix: right side unlinked, rare final glyph x with a poorly estimated table; bridge not linked).
- N2b FAILED both ways: A lacks power (T331 on-the-fly 3/8, Voynich 5% plants 7/12); T331 B base flags 3 and 5 types (y, aiin, daiin, dain, dy: fixed-spelling units of the verbose cipher are left-unlinked and constant-rate), Latin B 4. This is the confound stated in advance: N2 cannot separate on-the-fly nulls from fixed-spelling content units.
- Mixture FAILED: T331 A floor 2.7-2.8% (> 0.5%), A plants overestimated (3% plant, mid-line share 4.4%, estimate 17%).

## N1c variant (written 22:58, before running)

Reason: the Latin false flags come from one side dominating Lambda_a. A post-hoc null must show all three signs at once. Fresh controls not used to design it.

- Lambda_L = sum ln P(x) / P(x | F(t)); Lambda_B = sum ln P(y | x) / P(y); Lambda_R = sum ln P(y) / P(y | L(t)). Lambda_a = Lambda_L + Lambda_B + Lambda_R (identical to N1b).
- Flag: at least 10 mid-line tokens, Lambda_a >= 10, and Lambda_L > 0, Lambda_B > 0, Lambda_R > 0.
- Fresh positive controls: 4-type list at 3% and 5%, seeds 21, 22, 23. Pass: at 5%, at least 11 of 12 planted types flagged per layout.
- Fresh negative controls: T331 seed 9 (base), Latin at new offsets (A from word 20000, B from word 40000), and non-planted types in the fresh plants: at most 1 flagged type per text.
- Also reported (exploratory, already seen): the N1b texts under the N1c rule.
- Voynich verdict: supported if 2 or more flags in a layout; "no post-hoc null word types above the detection limit" if 0-1 flags and controls pass; control-failed otherwise.

## Outcome of N1c (22:58)

- Fresh positive control: A 10/12 at 5% (needs 11) FAIL; B 12/12 pass. Fresh negatives: T331 s9 0 and 0; Latin fresh A 1 (radix), Latin fresh B 2 (radix, ad; bridge Lambda only 0.2) FAIL.
- Decision (stop rule): no further N1 variants. The Voynich gives 0 flagged types in both layouts under N1, N1b and N1c; every control failure is a false flag in Latin (specificity) or a miss in A at 5% (power). Reported as control-failed; the absence of flags is read only through the sensitivity controls planted into the Voynich text itself, labeled exploratory.

## N3 suffix mirror (written 22:59, before running N3)

Same as N3 with the glyph at the word end: tokens with a next word in the line (k <= n-2), w[-1] = g, len(w) >= 2, rest = w[:-1] occurs at least 2 times as a whole word at positions k <= n-2. y = F(next); d(y) = log2 P(y | L(rest)) - log2 P(y | g) from the all-pairs table (first word's last glyph -> second word's first glyph) of the other fold. psi, se, testability, flag, positive control (g appended to random in-line words with a next word) and negative controls as for the prefix. Negative controls for both: T331 seed 9 base and Latin at the fresh offsets (A 20000, B 40000).

## Outcome of N3 (22:58)

- Positive controls: all pass (A 16/16, B 17/17 glyph-sides; planted psi .75-1.14, se <= .15).
- Negatives: T331 s9 0 flags in A and B; Latin fresh A 2 (prefix i .50, suffix d .54), Latin fresh B 2 (suffix d .73, suffix o .70): FAIL (allowed 1).
- Voynich: 0 flags; every psi between -.09 and .32. Formal verdict control-failed (specificity); exploratory reading through the in-text sensitivity control.

## N4. Class-level bridge (deletion) test for null classes spread over many types (written 23:00, before running)

Prediction: if a class of words contains post-hoc nulls (for example gibberish words each written once, or short filler words), deleting the class joins words that were adjacent when the junction was fitted, so across a deleted token the previous word's last glyph predicts the next word's first glyph, once the deleted word's own edges are held fixed. For content words this conditional link is near 0 (T327: word i -> i+2 L->F MI z about 0).

- Classes (fixed): C1 one-glyph words; C2 two-glyph words; C3 hapax (type occurs once in the layout); C4 types with 2-4 tokens; C5 long words (glyph count at or above the layout's 95th percentile); C6 words containing a rare glyph (a glyph under 0.5% of the layout's glyph tokens); ALL mid-line tokens (reference).
- Tokens: mid-line (1 <= k <= n-2). Statistic: CMI = I(L(prev); F(next) | F(t), L(t)) in bits, plug-in. Null: F(next) permuted among the class's tokens with the same (F(t), L(t)), 200 times; z = (obs - mean) / sd. Excess = obs - null mean.
- Flag: z >= 3.
- Positive controls (Voynich A and B, post-hoc insertion into in-line gaps as before, seed 41): (a) gibberish nulls at 3%, each a new word made of the first half of one random Voynich type and the second half of another (split at len // 2), drawn per insertion; C3 must be flagged. (b) one-glyph nulls at 3% drawn from the layout's three most common one-glyph words; C1 must be flagged. Also reported: (a) at 1%.
- Negative controls: T331 s9 base and Latin at the fresh offsets: at most 1 flagged class of the 7 per text.
- Voynich verdict per class: flagged = post-hoc nulls supported in that class (only if controls pass); no flags = no post-hoc null class at the detected rates.

## Outcome of N4 (23:02)

- Positive (a) gibberish 3% FAILED: C3 hapax z A -0.7, B 1.7. Positive (b) one-glyph 3% passed: C1 z A 3.2, B 9.5. Negatives: T331 s9 0 and 0; Latin 1 and 1 (ALL). Voynich: A 0; B 1 (ALL z 4.5).
- Cause: MI falls with the square of the null share inside a class, and the (F, L) strata split it further; the permutation runs across the whole text, so page style links L(prev) and F(next) on the same page (likely source of the B ALL z, also Latin 4.8 by syntax). Not interpreted.

## N4b. Class-level likelihood shift with edge-matched controls (written 23:04, before running)

Reason: a statistic linear in the null share, compared with tokens that share the deleted word's edges.

- Per mid-line token i: l_i = Lambda_a contribution = ln P(x) + ln P(y | x) - ln P(x | F(t)) - ln P(y | L(t)) (cross-fitted tables as N1b). Positive = looks like a post-hoc null.
- Class C (C1-C6 as N4). Strata: (F(t), L(t)). In each stratum with both C and non-C tokens, S += sum over C tokens of (l_i - mean of non-C l in the stratum). Null: C labels permuted within strata, 200 times; z = (S - mean) / sd. Shift = S / n_C (nats per token).
- Flag: z >= 3.
- Positive controls (fresh seed 61): gibberish nulls at 3% (C3 must be flagged, A and B) and at 1% (reported); one-glyph nulls at 3% (C1 must be flagged, A and B).
- Negative controls: T331 s9 base, Latin fresh offsets: at most 1 flagged class of 6 per text.
- Voynich verdict per class: flagged = supported only if controls pass.

## Outcome of N4b (23:05)

- Positive (a) gibberish passed: C3 z A 5.0, B 10.3 at 3%; A 4.3, B 9.0 at 1%. Positive (b) one-glyph FAILED: C1 z A -0.4, B 0.5 (genuine one-glyph words sit far below their edge-matched peers, shift -0.73 nats, so a 3% plant moves C1 toward 0 but not above it).
- Negatives passed: T331 s9 A 0, B 1 (C1, 103 tokens); Latin A 0, B 1 (C4).
- Voynich: A C3 hapax z 3.1 (+0.097); B C3 6.4 (+0.181), C6 rare glyph 3.2. Formal verdict control-failed (one-glyph).

## E1 (exploratory, decided after seeing N4b): which side carries the hapax shift? (written 23:06, before running)

Split l_i into Lambda_L (left edge unlinked), Lambda_B (bridge linked) and Lambda_R (right edge unlinked) and repeat the N4b shift with (F, L) matching, and with (F, L, page) matching. Expectations: post-hoc gibberish nulls shift all three, and only nulls shift Lambda_B; misread or odd spellings, or fused words with an odd edge, shift Lambda_L and/or Lambda_R with Lambda_B near 0. Reading: hapax bridge z >= 3 with the planted gibberish also showing bridge z >= 3 would point to nulls among hapaxes; bridge z < 2 with edge z >= 3 points to spelling or transcription effects at the edges. Exploratory only.

## E1 outcome (23:03, exploratory)

B hapax class (ZL): left unlinked z 3.8, bridge linked z 2.9 (page-matched 3.1), right unlinked z 4.1, the post-hoc insertion signature on all three sides; T331 and Latin hapaxes about 0 on every side; gibberish 3% plant raises all three (6.8, 5.9, 7.4). A hapax: left 1.7, bridge 0.2, right 3.3 (edges only). Calibrated against the plant, the B shifts match about 17-26% of B mid-line hapax tokens behaving as post-hoc insertions (about 1.4-2.1% of B tokens). Chosen after looking, with 48 z values scanned: needs confirmation.

## E2. Confirmation of the B hapax signature (written 23:05, before running)

- Same statistic as E1 for class C3 hapax, (F, L) matching and (F, L, page) matching, 200 permutations, seed 81.
- Data: (1) IT2a transcription (independent transcriber), layouts B and A, loaded with the zl_lines parser on IT2a-n.txt. (2) ZL B split into two halves by page order parity (even and odd page index in order of appearance), classes and tables computed inside each half.
- Positive control: IT B with gibberish nulls at 3% (seed 91): bridge z >= 3 required, else E2 is control-failed.
- Replicated if: IT B (F, L) matching has bridge z >= 2, right z >= 2 and left z >= 1; and both ZL B halves have bridge z >= 1.5. Not replicated if IT B bridge z < 1. In between: undecided.
- IT A is reported for comparison (ZL A showed edges only).

## E2 outcome (23:04)

Positive control passed (IT B gibberish bridge z 6.3). IT2a B: left 3.6, bridge 3.0, right 3.3 (page-matched bridge 4.3): IT condition met. ZL B halves: bridge 1.5 (even pages) and 0.6 (odd pages): halves condition failed. Verdict: undecided. IT A: edges only (right 3.6, bridge -0.6), as ZL A.

## E3 (exploratory, no decision rule): where does the B hapax bridge link sit?

Per-section E1 statistics (sections by the $I header code, tokens scored on the whole B text), and the 40 B hapax tokens with the largest bridge score, with their neighbors, page and line, to see whether they look like gibberish, fused words, fragments around drawings, or labels.

E3 note (23:06): top B hapax tokens cluster in paragraph first lines (p/f gallows, long words). Exploratory E3b: repeat the B hapax side shifts (ZL and IT2a) excluding paragraph first lines, and with (F, L, first-line flag) matching. If the bridge z drops below 2 without first lines, the B signal is read as first-line style, not nulls.

E3b outcome (23:05): without first lines, B hapax ZL left 2.1, bridge 2.6, right 2.4; IT2a 1.9, 2.0, 1.9; first-line matching leaves the bridge at 3.0 / 2.4. Not explained by first-line style.

E4 (exploratory, 23:06): side shifts by type-frequency band (1, 2, 3-4, 5-9, 10-29 tokens), each band against edge-matched tokens of types with 30+ tokens, ZL and IT2a, A and B. Reading: insertion-like behavior confined to hapaxes (bands 2+ near 0 on the bridge) fits one-off inserted words; a smooth decline with frequency on every side fits a table artifact favoring frequent types.

E4 outcome (23:06): edge shifts appear in every rare band against frequent types (table artifact on the edges). The B bridge shift is confined to hapaxes (ZL z 3.9, IT2a 4.0; bands 2+ from -0.3 to 1.2). A: weak bridge across all rare bands (0.6-2.7), not hapax-specific. Stop here; report.
