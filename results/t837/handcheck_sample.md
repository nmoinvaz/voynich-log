## H1: num_id 22, STRUCTURE.md line 40, token `.21`, cites F396 F466

context: It is firm but small: .10 / .21 bits (F466), or 2–4% of a first glyph's

- F396 (T384): T384b: the commonest words are not written whole from memory, exempt from the junction. The junction's share of first-glyph choice for the commonest rests over rare rests is 1.01 / .98 in B (ZL / IT2a) and 1.83 / 1.07 in A, far above exempt surrogates (-1.11 to -.60); aiin or edy bend their first glyph to the previous ending as much as rare words. The first glyph is chosen anew for every token, against a whole-word code for common words || rho ZL A 1.83 (1.11-4.72), ZL B 1.01 (.71-1.40), IT2a A 1.07 (.64-2.35), IT2a B .98 (.67-1.43); shares H/M/L .017-.042 || First glyphs redrawn among each rest's own alternatives, junction on every class (uniform, rho .67-1.43) or not on the commonest (exempt, -1.11 to -.60); pass in all 4 cells || The junction explains only 2-4% of first-glyph freedom given the rest. A: ZL and IT2a disagree (more vs alike); the classes are rests (a word minus its first glyph), so 'the commonest words' means words whose rest is among the commonest, such as aiin or edy after any first glyph (T648)

- F466 (T414): Method: a word-level bootstrap over quires inflates mutual information several-fold (T225 a0b0 .079 became .32-1.29), because a quire drawn twice repeats exact word pairs that shuffle nulls never do; word-level items (1, 3, 5, 7, 9) need a delete-one-quire jackknife instead. Item 2's junction interval is .099 [.078, .101] / .209 [.193, .234] bits (IT2a .079 / .195), same-glyph O/E below 1 in both; item 8's m excess .142 [.085, .196] (IT2a .152 [.094, .207]); item 10's end lock lower bounds .76-.79 vs best language .58; item 9's plume link .016 bits [.008, .025]; item 4's break junction at most a fifth (A) / a twentieth (B) of the in-line one || bootstrap MI .079 -> .32-1.29; junction .099 [.078,.101], .209 [.193,.234]; m .142 [.085,.196]; end lock lower .76-.79 || Failed bootstrap kept as boot/boot_item1_ZL_A.json || Items 2, 4, 8, 9, 10 got 200 draws (machine load ~100) instead of 1,000; item 6 kept 1,000



## H2: num_id 472, STRUCTURE.md line 202, token `.60`, cites F519

context:  words are more even than European words (CV .35–.37 vs .45–.60) but no more than Hebrew and Arabic, wh

- F519 (T443): Voynich words are not written to a fixed spoken length with some signs said long and some short: the best long/short split of the glyphs, fitted on half the pages, makes the other half's beat counts no more even than the same search makes German's (R .873 ZL / .864 IT2a vs German .873, other languages .90-.96, Naibbe .871), where a planted Latin budget gives .741. Premise check: Voynich words are more even in length than European words (CV .35-.37 vs .45-.60) but no more than Hebrew and Arabic, whose scripts leave most vowels unwritten (.32 / .36), or the generators (.31 / .33) || R: Voynich .873/.864; natural .873-.961; Naibbe .871, Timm .964; planted s=1 .741, s=2 .938; CV signs/word: Voynich .368/.348, Hebrew .318, Arabic .357, Naibbe .314, Timm .327, European .45-.60 || 12 natural Bibles, Naibbe and Timm; planted Latin duration budgets s = 1 (detected) and s = 2 (missed) || Power only for a strong budget: the mild plant (s = 2) is missed. Length left unmarked in the script leaves no trace here; abjads show that unwritten vowels alone give Voynich-like evenness



## H3: num_id 473, STRUCTURE.md line 202, token `.32`, cites F519

context:  than Hebrew and Arabic, which leave most vowels unwritten (.32 / .36), or the generators | T443, F519 

- F519 (T443): Voynich words are not written to a fixed spoken length with some signs said long and some short: the best long/short split of the glyphs, fitted on half the pages, makes the other half's beat counts no more even than the same search makes German's (R .873 ZL / .864 IT2a vs German .873, other languages .90-.96, Naibbe .871), where a planted Latin budget gives .741. Premise check: Voynich words are more even in length than European words (CV .35-.37 vs .45-.60) but no more than Hebrew and Arabic, whose scripts leave most vowels unwritten (.32 / .36), or the generators (.31 / .33) || R: Voynich .873/.864; natural .873-.961; Naibbe .871, Timm .964; planted s=1 .741, s=2 .938; CV signs/word: Voynich .368/.348, Hebrew .318, Arabic .357, Naibbe .314, Timm .327, European .45-.60 || 12 natural Bibles, Naibbe and Timm; planted Latin duration budgets s = 1 (detected) and s = 2 (missed) || Power only for a strong budget: the mild plant (s = 2) is missed. Length left unmarked in the script leaves no trace here; abjads show that unwritten vowels alone give Voynich-like evenness



## H4: num_id 475, STRUCTURE.md line 203, token `.77`, cites F525

context: ) | no designed script reaches the Voynich's word-end lock (.77) with a word-sized vocabulary; Korean s

- F525 (T441): T441a: the Voynich is not a newly designed script for a spoken language: no designed script (Hangul blocks, Cherokee, Vietnamese syllables, Esperanto, Coptic, Armenian) reaches the Voynich's word-end lock (V .774) with a word-sized vocabulary; Korean blocks reach .831 but with only 510 distinct units against the Voynich's 2,537-2,681 per 10,000 tokens || Voynich V .774 / .774, T 2,537 / 2,681; Korean blocks V .831, 510 units || designed-script Bibles; T402's end-lock measure || T402 had no non-alphabetic scripts; this adds them



## H5: num_id 503, STRUCTURE.md line 216, token `540`, cites F544

context: eat patterns of 108 languages under simple schemes | 538 of 540 language × scheme pairs excluded, but o

- F544 (T001): Correction to F001 (exploratory, from the 2026-12-21 prompt audit): F001 excluded 538 of 540 language x scheme pairs only for schemes without a spelling habit. If each letter or 2-letter chunk has k homophones and the scribe reuses the variant he used last with probability p within a window of W words, Latin, Italian and German pass the lag1/lag2 repeat bar (e.g. Latin letters k=4, p=.9, W=5: lag1 1.35, lag2 2.96 vs bar 1.06/1.17); word-level schemes still fail. The passes overshoot (lag2 up to 7.8 vs Voynich 1.38-1.57), and lags 3-10 and other traits were not scored, so F001 holds only as 'no natural language under a habit-free scheme' || passes: Latin letter 3/6, chunk2 3/6; Italian letter 4/6, chunk2 4/6; German letter 4/6, chunk2 2/6; word 0/18 || none (exploratory check) || bar is a lower bound only; overshoot not penalized; T4xx follow-up fits k, p, W on A and scores lags 1-10 on B



## H6: num_id 582, STRUCTURE.md line 230, token `2.32`, cites F412

context: language's glyph entropy is 2.98 bits vs the Voynich's 2.09–2.32; even 4 consonant glyphs leave 2.59–2.8

- F412 (T394): A fast scribe's reduced table, with vowels one glyph each and consonants merged, can't produce the Voynich's low glyph entropy. At the Voynich's own 15 consonant-like units the lowest of ten European languages has h2 2.98 bits (German) against the Voynich's 2.09-2.32. Even merging all consonants into 4 glyphs leaves 2.59-2.84. Homophonic consonants raise it (3.19-3.61). The low entropy comes from fixed glyph order, not a small alphabet || Voynich h2 ZL A 2.324, B 2.090, IT2a A 2.320, B 2.097; languages plain 3.09-3.36; M k=15 2.98-3.30; M k=4 2.59-2.84; H 3.19-3.61 || Ten Bible languages, 40k words, Sukhotin vowels, random consonant partitions (3 per k, median) || Random consonant groups; a phonetic grouping (b/p, d/t, g/k) was not tried, though k=4 bounds any grouping's reach at that size. The Voynich's Sukhotin split has 5 vowel-like glyphs (a e n o y), like Latin, Italian and Spanish



## H7: num_id 584, STRUCTURE.md line 230, token `2.59`, cites F412

context: s vs the Voynich's 2.09–2.32; even 4 consonant glyphs leave 2.59–2.84. The low entropy comes from fixed 

- F412 (T394): A fast scribe's reduced table, with vowels one glyph each and consonants merged, can't produce the Voynich's low glyph entropy. At the Voynich's own 15 consonant-like units the lowest of ten European languages has h2 2.98 bits (German) against the Voynich's 2.09-2.32. Even merging all consonants into 4 glyphs leaves 2.59-2.84. Homophonic consonants raise it (3.19-3.61). The low entropy comes from fixed glyph order, not a small alphabet || Voynich h2 ZL A 2.324, B 2.090, IT2a A 2.320, B 2.097; languages plain 3.09-3.36; M k=15 2.98-3.30; M k=4 2.59-2.84; H 3.19-3.61 || Ten Bible languages, 40k words, Sukhotin vowels, random consonant partitions (3 per k, median) || Random consonant groups; a phonetic grouping (b/p, d/t, g/k) was not tried, though k=4 bounds any grouping's reach at that size. The Voynich's Sukhotin split has 5 vowel-like glyphs (a e n o y), like Latin, Italian and Spanish



## H8: num_id 633, STRUCTURE.md line 241, token `100%`, cites F482 F483 F490 F531 F532 F536 F537

context: harper order-5 model with 32 restarts agrees: 8 controls at 100%, Voynich best .06, Timm .05. With two s

- F482 (T423): Blind word halves do not read the Voynich: an MDL segmenter recovers Naibbe's word split (93%) and the homophonic solver then reads Naibbe at .792 with a Bible-Latin model, but on the Voynich no language of 10 solvable reaches half its control's gain; best Dutch A .31, and the text is unreadable || Naibbe mdl .792 (.785-.796), split match .931; closer segmenter .013; Voynich best share A Dutch .31 (gain +.072 vs control +.235), B French .24; 472 Voynich A unit types || Naibbe positive control passed (.792 >= .60); 10 of 16 language controls solvable at >= .60 (Czech, Polish, Hebrew, Arabic, Croatian, Spanish below); T425 Timm false-alarm check passed (F483) || Bible language models only; words split into at most 2 parts; units seen 5+ times; one solver setting (8 restarts x 4M moves); Dutch and English shares rise on repetitive en/th text

- F483 (T425): The blind word-halves pipeline raises no false alarm on Timm's generated text (best non-Arabic Dutch .37 < .5), and its Naibbe and control phases reproduce T423 exactly on a second machine; Timm's best share exceeds the Voynich's (.31), so on this solver the Voynich looks no more language-like than a generator || Timm best Dutch .37, English .28, rest <= .07; Naibbe .792 and 16 control accuracies identical to T423 || Same seeds as T423; positive controls as in F482 || One generated text (Timm); the first report printed an empty Voynich section with a refuted verdict, fixed in 242079c and regenerated

- F490 (T429): With 32 restarts the order-5 word-halves solver gets 8 of 16 controls back (all at 100%), and the Voynich still reads as no language: best share .06 (B Turkish, B Latin), no higher than Timm's generated text (.05). Restarts did not fix everything: Naibbe seed 1 (.179) and French, Spanish and Portuguese still fail, so for those texts the order-5 score may prefer a wrong key || Naibbe mdl .903 (.179-.909); controls 100% for Latin, Italian, German, Hungarian, Dutch, Greek, Turkish, English; French 25%, Portuguese 42%, Spanish 5%; Voynich best B Turkish .06, B Latin .06, A Hungarian .03; Timm best Latin .05 || Naibbe gate passed; 8 of 16 solvable (rule's minimum); Timm no false alarm || Exactly at the 8-control minimum; order-5 control gains are 5-10x the trigram's, so shares are on a smaller scale than T423's; Bible models only

- F531 (T444): T444 (method): keeping the better-scoring key of a frequency-matched start (noise 1e-3) and a noisy start (.1) does not generalize: it solves 10 of 16 controls at order 5 (T429: 8), but its two extra solves (French, Spanish) are in the development set it was chosen on; held out it solves 6 of 10 (German, Hungarian, Dutch, Greek, Turkish, English), the same as T429, below the >= 7 bar. Portuguese 42%, Polish 39%, Croatian 23%, Arabic 18%, Hebrew 10%, Czech 6% || solvable 10/16 (T429 8); held-out 6/10 (bar 7); Naibbe mdl .903/.907/.909 || Naibbe mdl rows reproduce #55 and #57 || pair chosen post hoc on T436's 9 cases; solver binary swapped mid-run for an identical-output build (90738f0)

- F532 (T444): T444 (Voynich): with 10 solvable controls the Voynich, segmented by mdl into units and solved at order 5 with two starts per solve, reads as none of Latin, Italian, German, French, Spanish, Hungarian, Dutch, Greek, Turkish or English: best share of a language's own control gain .05 (B Greek, French, Turkish; T429 .06), against a .5 bar; Timm's generated text reaches .09 (French), above every Voynich share || Voynich best share .05 (bar .5, lead .2); Timm .09 || 10 solvable controls (rule needs 8); Timm false-alarm check passes || covers only these 10 languages under this unit segmentation and a one-letter-per-unit key

- F536 (T446): T446: at order 5 the unread controls were search-limited: four times the moves per restart (16M x 32, two starts) reads Portuguese (42% at 4M), Polish (39%) and Croatian (23%) at 100%, 3 of 6 against a bar of 3; Arabic 16%, Hebrew 9% and Czech 6% stay unread. Naibbe mdl median .907 || Portuguese/Polish/Croatian 100% (4M: 42/39/23); Arabic 16, Hebrew 9, Czech 6; Naibbe .907 || Naibbe mdl median >= .85 passes || solver binary swapped mid-run (identical output)

- F537 (T446): T446 (Voynich): the Voynich reads as none of Polish, Croatian or Portuguese by T446's per-language rule (share < .5 on both layouts): Polish B .26 (the highest Voynich share of any order-5 run, but A .00 and a degenerate decode such as 'mbuz.i.zez.rauouiemzeuuiemuuou'), Croatian A .10, Portuguese B .06; Timm no false alarm (Croatian .04). With T444 (F532), 13 of 16 languages are now excluded at order 5; Czech, Hebrew and Arabic remain unreadable || Polish B .26 / A .00; Croatian A .10 / B -.02; Portuguese B .06 / A -.02; Timm best .04 || 3 solvable controls; T423's whole-design rule (8 solvable) is not met, so the script prints undecided || one-letter-per-unit key under mdl segmentation only



## H9: num_id 668, STRUCTURE.md line 248, token `.08`, cites F474 F475 F476

context: ion: at most 7–11% of tokens could be castled (A .11, B .07–.08), about 0.5% if by whim; castling sorts

- F474 (T424): T424a: most Voynich words are not castled (vowels gathered in the middle, consonants moved to the two ends): castling breaks vowel alternation, and the most castling any of 17 natural texts can take and still look no more castled than the Voynich is .11 of tokens in A and .07-.08 in B (best source Croatian; Latin .02 / 0, Pliny .06 / .04), for both castling moves tried. Exploratory: ten open-syllable languages (Bantu, Austronesian, Somali) allow at most .15 (A) / .10 (B) || allowed rate A .11, B .07-.08; Latin .02/0; Pliny .06/.04; syllabic sources <= .15/.10; detection thresholds B1* .30, A* .40 || 8/8 held-out languages inside the natural range at p = 0; full castling leaves it in 17/17 texts (pass) || Bound rests on the most favorable source; under full castling Sukhotin's split agrees with true vowels only 62-65%, so the bound holds for castling followed by a one-glyph-per-letter key, not a homophonic key

- F475 (T424): T424b: words do not occur both plain and castled beyond a handful, so castling by whim with a fixed spelling is at most about 0.5% of tokens: castled pairs in A z 3.6 / 3.6 (13 attested vs 6.2 expected, edge move), B 2.7 / 1.8, half move .1-1.1, while a planted 2% gives z 11-27 in every cell. Exploratory: A's excess (about 7 types) is rare one-offs of o-/y-first words (oty -> toy, otar -> toar), a swap of the first two glyphs; placebo moves show nothing (z <= 1.7) || A edge z 3.6/3.6 (13 vs 6.2); B 2.7/1.8; planted 2% z 11-27 || Natural texts unplanted z < 3 in 17/17; planted 10% found 17/17; Voynich with 10% planted found in all four cells (pass) || Placebo section added after the scored result; blind to always-castled word lists, homophonic keys and adapting end glyphs

- F476 (T424): T424c: castling, alone or followed by a key, does not make the Voynich's sorted glyph order: castling sorts letters by class, but the Voynich fixes the order of individual glyphs. Order rigidity Voynich .85-.89 vs natural .64-.72 and castled .64-.71; place rigidity .51-.55 vs .11-.24, castled .27-.38; end lock .78-.81 vs .27-.45, castled .31-.45; castled alternation falls to .93-1.13, below the Voynich's 1.24-1.33. No key (none, homophonic, verbose) brings a castled Latin, Italian or German into the Voynich's band on all four || order .85-.89 vs .64-.72 vs castled .64-.71; place .51-.55 vs .11-.24 vs .27-.38; end lock .78-.81 vs .27-.45 vs .31-.45; A* castled .93-1.13 vs 1.24-1.33 || Premise holds (Voynich outside the natural range on both rigidity measures); a homophonic key alone moves the measures < 10% of the natural range || Verbose key is T391's (Voynich pair merges, seed 1); no Naibbe-style table castled; three source languages



## H10: num_id 673, STRUCTURE.md line 249, token `.07`, cites F477

context: he Voynich's types have one (.19–.21 vs European Bibles .03–.07); moves can't lower glyph entropy (expl

- F477 (T426): A cipher of fixed chess-like moves inside the word (each letter type moved by its own rule) does not fit: fixed moves sort each word's letters, leaving no anagram pairs (Latin sorted by a fixed rank: 0 of its types), but about a fifth of the Voynich's types have an anagram partner (.19-.21 ZL and IT2a, A and B), 3-5x European Bibles (.03-.07) and close to the Hebrew Bible's short consonantal words (.19). Moves also cannot change glyph frequencies, so they cannot lower the Voynich's glyph entropy (T394); optional moves (castling by whim) leave few pairs (T424b) || anagram-partner type share Voynich .187-.209; Bibles Latin .045, Italian .041, German .069, French .059, Spanish .051, Croatian .064, Greek .026, Hebrew .186; sorted Latin .000 || Sorted Latin as the fixed-move case || Exploratory; no null for alphabet size and word length, which raise chance anagram pairs (as in Hebrew); a cipher with optional or context-dependent moves is not covered



## H11: num_id 741, STRUCTURE.md line 266, token `.13`, cites F392

context: d-line (z 5.6; IT2a 7.9); matched for length (exploratory) +.13/+.23 (ZL / IT2a), and `ch` +.13. The gl

- F392 (T379): By the fixed rule, sh is a lead-in at line starts: deleting it leaves a word used mid-line for 78% of line-initial sh-words against 56% of mid-line ones (+.22, z 5.6; IT2a 77% vs 46%, +.31, z 7.9). The glyphs that rise at line starts (y, s, d, t) show no lead-in. Exploratory: matched for word length the gap shrinks to +.13 (IT2a +.23) but stays positive at every length; ch shows +.13 (z 3), also length-matched. So the scribe may prefix a ch/sh stroke to an ordinary word where the line begins || ZL A+B start: sh 183 line-initial, 78% vs 56%, +.22, z 5.6; ch 137, 76% vs 63%, +.13, z 3.1; A sh +.15 (3.2), ch +.20 (4.0); B sh +.21 (4.0), t +.17 (3.6). IT2a sh 182, 77% vs 46%, +.31, z 7.9. Length-matched sh +.13 / +.23, ch +.13 / +.13. End side: o +.24 (3.2), l -.10 (-4.5) || Latin poured into the Voynich lines: plain shows no lead-in; e prepended to line-initial words (.5) found alone (76% vs 9%, z 50.6) || Line-initial sh-words are slightly shorter (3.85 vs 3.97 glyphs), which explains part of the gap; what follows sh may differ by position for reasons other than a lead-in. The length match is post hoc



## H12: num_id 747, STRUCTURE.md line 266, token `.65`, cites F392

context: nd +.43; exploratory, T778); with language held both stay (+.65 and +.42), while labels show none on fe

- F392 (T379): By the fixed rule, sh is a lead-in at line starts: deleting it leaves a word used mid-line for 78% of line-initial sh-words against 56% of mid-line ones (+.22, z 5.6; IT2a 77% vs 46%, +.31, z 7.9). The glyphs that rise at line starts (y, s, d, t) show no lead-in. Exploratory: matched for word length the gap shrinks to +.13 (IT2a +.23) but stays positive at every length; ch shows +.13 (z 3), also length-matched. So the scribe may prefix a ch/sh stroke to an ordinary word where the line begins || ZL A+B start: sh 183 line-initial, 78% vs 56%, +.22, z 5.6; ch 137, 76% vs 63%, +.13, z 3.1; A sh +.15 (3.2), ch +.20 (4.0); B sh +.21 (4.0), t +.17 (3.6). IT2a sh 182, 77% vs 46%, +.31, z 7.9. Length-matched sh +.13 / +.23, ch +.13 / +.13. End side: o +.24 (3.2), l -.10 (-4.5) || Latin poured into the Voynich lines: plain shows no lead-in; e prepended to line-initial words (.5) found alone (76% vs 9%, z 50.6) || Line-initial sh-words are slightly shorter (3.85 vs 3.97 glyphs), which explains part of the gap; what follows sh may differ by position for reasons other than a lead-in. The length match is post hoc



## H13: num_id 937, STRUCTURE.md line 385, token `6`, cites F591

context: llowing differing, matches the A/B gates closely but misses 6/5 of 12 traits, always word-pair MI, ne

- F591 (T524): T524 (registered, fresh seeds): one cipher scribe for both sections, with one concentrated deck (s 2) and one joining habit (f .15), only following the chart more strictly in B (q .70 vs .50), reproduces the A and B gates closely, but not well enough to be favored: split share 26.7%/38.6% (Voynich 33.2/41.2), singletons 72.7/72.3% (68.8/67.9), edge +.127/+.238 (+.138/+.250), reader 99.38-99.50%; A misses 6 and B 5 of 12 traits, always word-pair MI, near-repeats and drift || medians of seeds 550-554; h2 glyphs A 2.173 vs 2.324 (out by .001 bit); B types per 10k 3,118 vs 2,307, word-length CV .478 vs .354 || T515 A seed 520 reproduced byte for byte; reader >= 99% all ten seeds: pass (B seed 550 rescored here: misses [wordmi, near, drift, types, CV]) || none of near-repeats or drift has a mechanism in this model; f .15 costs B's types and CV traits relative to T509's f .06



## H14: num_id 966, STRUCTURE.md line 392, token `1`, cites F606

context: ng revisions replicates T533's level on new seeds: B misses 1 of 12, A 2; still too many word types i

- F606 (T535): T535 (registered, no fitting, fresh seeds): T531's combined cipher scribe (concentrated deck s 2, nearest-card habit h .4, run-together words f .08) with T530's edge-keeping strict quire revisions in place of T522's misses a median of 1 of 12 traits in B (4,2,1,1,1) and 2 in A (3,2,1,2,2), the coupling restored (edge +.244/+.125 vs Voynich +.250/+.138; T531 +.164/+.087), drift +.291/+.230, near-repeats +27.2/+37.3% (Voynich +29.4/+24.9), reader >= 99.26%; this replicates T533's level on new seeds with all settings fixed in advance. Still off: word types per 10k in B (3,038 vs 2,307, missed 5/5), A's near-repeats and halves, split share (26.3/16.2% vs 41.2/33.2%) and h2 || ablation B seeds 610-612: full 2 misses, h 0 3 (word-pair MI, near), r 0 3 (word-pair MI, drift, types), f 0 2 (types in band, 2,344 per 10k) || edge-keeping off reproduces T531 B seed 580 byte for byte; no edge edits or shared spellings; reader >= 99.26%: pass (all 10 verdict texts rescored here, identical misses) || not a blind design: every part was chosen on the same Latin Bible, Voynich targets and quire boundaries; matches are within the T448 bands only; Note (T483): the plaintext is the first 56,000 letters of Genesis (to about 24:53)



## H15: num_id 986, STRUCTURE.md line 403, token `4`, cites F635

context: - 2026-12-22: **T565: keeping only 4 of the 6 tables in use is the first car

- F635 (T565): T565: a scribe who keeps only 4 of his 6 tables in use writes fewer distinct words and more one-off words that split into two common words (B types 2,699 per 10k vs Voynich 2,307 and T535's 3,038; B split share 36.4% vs 41.2% and T535's 26%), the first lever on the card stock that moves both; but edge coupling halves (B +.119, A +.067 vs +.250/+.138) and with R misses on all ten texts, A's split share stays at 22%, and B types are +17% (bar 10%), so median misses are B 3, A 4; the coupling loss likely comes from the chart, which names tables that are put away (after y, the commonest final glyph), so the scribe draws a card instead || B fit k 6/4/3: types 3,217/2,764/2,444, split 24.8/35.5/38.7%, h2 2.251/2.228/2.121, misses 1/3/4; k 2 unreadable; verdict k 4 h2 2.221/2.185, singletons 64.5/66.2% || k 6 reproduces T535 B seed 610 byte for byte; hidden k 3 recovered; reader >= 99%; B seed 800 rescored here: misses edge, R, near, consistent with the raw values || the tie-break (types error, then larger k) was the agent's, the issue gave none



## H16: num_id 1008, STRUCTURE.md line 410, token `2,113`, cites F649

context:  prefix-suffix pair per written word brings B's word types (2,113) and length spread (CV .344) into range

- F649 (T579): T579: capping T572's scribe at two half-word units per written word (lift the pen after one prefix-suffix pair) brings B's word types and length spread into range (types 2,113 against 2,307, length CV .344 against .354, mean length 4.51 against 4.62) and A's coupling and R into band on 5/5 seeds (edge +.141 against +.138), but B coupling falls short (+.194 against +.250, edge trait missed on every seed), one-off words drop (singletons B 47.6% against 67.9%), and about 95% of written words are exactly two half-units, so halves misses on all ten texts; cap 3 keeps singletons (about 67%) but overshoots coupling, with R out of band at every p_h || fit: no cell met edge within 20% and split within 15%; fallback picked cap 2, p_h .05 (edge 21.1% off); verdict median misses B 3, A 3; A types 2,239 against 2,966; split B 38.2%, A 26.9%; near-repeats B +27.5%, A +28.1% || cap 0 reproduces T572 B and A seed 850 byte for byte; cap 2 on T547's base reproduces results/t547 B and A seed 690 byte for byte; reader >= 99.1%; B seed 890 rescored here: misses edge, halves, as logged || the cap counts half-word units as T547 did (prefix or suffix 1, whole word 2); the reading 'two full pairs per word' was not run



## H17: num_id 1009, STRUCTURE.md line 410, token `.344`, cites F649

context: en word brings B's word types (2,113) and length spread (CV .344) into range and A's coupling into band,

- F649 (T579): T579: capping T572's scribe at two half-word units per written word (lift the pen after one prefix-suffix pair) brings B's word types and length spread into range (types 2,113 against 2,307, length CV .344 against .354, mean length 4.51 against 4.62) and A's coupling and R into band on 5/5 seeds (edge +.141 against +.138), but B coupling falls short (+.194 against +.250, edge trait missed on every seed), one-off words drop (singletons B 47.6% against 67.9%), and about 95% of written words are exactly two half-units, so halves misses on all ten texts; cap 3 keeps singletons (about 67%) but overshoots coupling, with R out of band at every p_h || fit: no cell met edge within 20% and split within 15%; fallback picked cap 2, p_h .05 (edge 21.1% off); verdict median misses B 3, A 3; A types 2,239 against 2,966; split B 38.2%, A 26.9%; near-repeats B +27.5%, A +28.1% || cap 0 reproduces T572 B and A seed 850 byte for byte; cap 2 on T547's base reproduces results/t547 B and A seed 690 byte for byte; reader >= 99.1%; B seed 890 rescored here: misses edge, halves, as logged || the cap counts half-word units as T547 did (prefix or suffix 1, whole word 2); the reading 'two full pairs per word' was not run



## H18: num_id 1023, STRUCTURE.md line 413, token `-12.1`, cites F659

context: ike than any spelling habit (-5.1 against about -1; Voynich -12.1), but repeats whole runs of cipher word

- F659 (T577): T577: a cipher scribe who, when a Latin word is already on the open sheet, copies the cipher he wrote for it there makes partner leaves more alike than any spelling-level habit (partner excess -5.12 against -0.31 for the same scribe without copying, and about -1 for T554 and T567) but reaches under half the Voynich's -12.12 and is inside the interval on 0/5 seeds; copying costs elsewhere, since a Latin word is several cipher words and copying repeats whole runs: word-pair MI rises (B .282 against .082), coupling falls (B +.189 against +.250), near-repeats thin (B +5.4% against +29.4%), and the same word twice in a row becomes rarer (O/E A .46, B .54 against .64, .53 without copying on seed 870; exploratory, scored here with T549's measure) || c 1.0 per seed -5.20, -4.17, -5.12, -4.25, -7.43; c .5 -1.06; Latin words copied B 45.6%, A 33.6%; T448 misses B 5, A 6; types B 2,300 || c 0 reproduces T535 B seed 610 and T567 B seed 820 byte for byte; Voynich -12.12; reader >= 99% on 30 texts; B seed 870 rescored here: misses edge, R, wordmi, near, halves, as logged || each Latin word is cut on its own so it has a cipher form to copy (a change from T535, fixed in the plan); the word-bounded c 0 arm separates it from copying



## H19: num_id 1028, STRUCTURE.md line 415, token `41%`, cites F661

context: ing in band in both sections (B +.250, A +.134), but writes 41% too many word types (F661).**

- F661 (T585): T585: a chart's junction coupling is only partly predictable from the desk alone (P(g|c) = .70 table named for c + .30 deck mix, spellings uniform, endings from T535 B seed 610): over the 12 new n and l arms predicted MI ranks B edge excess at rho +.55 (bars .3 and .8), though it ranks the 12 seen arms at +.95; the formula separates large differences but not the new arms' narrow range (.23 to .28), and all four beta3 arms sit .018-.030 below the fit (post hoc); exploratory: T535's scribe with r named for gamma2 holds on fresh seeds 920-924 with coupling in band in both sections (B +.250 against +.250, A +.134 against +.138; R .139, .070; median misses B 1, A 2), the first setting to fit A's coupling and B's together, but B types run 41% high (3,249 against 2,307 per 10k, missed on 5/5) || rho 11 distinct new arms +.59; T571 y arms +.94, T576 r arms +.83, all 24 +.82; without beta3 +.88 on 10 new arms; A types 3,299 against 2,966 || r2 reproduces T535 B seed 610 byte for byte; reader >= 99.24% on 70 texts; formula and predictions committed before generation (3286139); r-to-gamma2 seed 920 rescored here: B misses types, A misses near, as logged || the r-to-gamma2 arm was picked after T576 saw it; n to alpha and l to beta1 are both r2 (one text under two names); the agent's note that scripts/data_graphs.py differs from the canonical copy compared it with the older 1.4.3 plugin cache: it equals the canonical 1.4.4



## H20: num_id 1040, STRUCTURE.md line 419, token `.25`, cites F665

context: run-on is what lifts A's coupling out of band (x 0 +.141, x .25 +.192), while the six-table scribe with

- F665 (T593): T593: section A's scribe following the chart less often does not bring A's coupling into band: on T581's scribe (x .5, p_h .025), lowering A's chart share q from .50 to .10 lowers edge excess steadily from +.205 to +.170 but leaves it above band on 5/5 seeds at q .10 (Voynich +.138), closing about half the gap; collected from stored verdicts (exploratory), A's coupling along the model line is +.121 for T535's six-table scribe, +.109/+.145/+.212 with the inner lift at p_h .025/.05/.10 (T572), +.141 with the cap of 2 (T579, but types -24%), +.192 with run-on x .25 (T580) and +.206 at x .5 (T581): run-on is what lifts A out of band, and it is also what supplies A's word types || q .50/.40/.30/.20/.10: edge +.205/+.192/+.179/+.173/+.170, R .123/.118/.109/.109/.108, types 2,547/2,553/2,533/2,482/2,482, median misses 4/4/4/4/3; halves missed on 17/17 fit texts || q .50 reproduces T581 A seed 910 byte for byte (reader 99.19%); reader >= 98.96% on 17 texts; q .10 A seed 480 rescored here: misses edge, near, halves, as logged || the issue asked for 4/5 fit seeds but named three (480-482), a coordinator error; the plan, committed before generation, added seeds 483-484 at q .10 for the refutation test only, and 480-482 alone miss 3/3; B and the verdict stage were not run



## H21: num_id 1083, STRUCTURE.md line 457, token `111`, cites F730

context: - 2026-12-22: T648: 111 statements reworded to match their find

- F730 (T648): T648: STRUCTURE.md said more than its findings in 95 of 236 statements (68 overstated, 10 outdated, 9 with a number that differs, 8 with no source), 13 of them enough to change what a reader takes away, such as item 3's 'only through the first glyph', 'm stands for r', t at line starts, and readers that recover 99% only with the tables; 111 rewordings are applied || 141 statements supported as written; numbers with no logged count: item 10's 92-96%, 99% and 35% / 6.5%, the 1,391 / 2,220 word cores, the acrostic's 3 bits and 3.97 || 10 made-up errors planted in a copy, 9 caught (bar 8), no false flags; checked here: all 111 old texts occur once and do not overlap, and 7 of the largest checked against their findings and T632's table || the planted errors were written and found by the same agent, so the control measures the procedure, not an independent reader; the four linked charts were not checked



## H22: num_id 1120, STRUCTURE.md line 474, token `.028`, cites F874

context: atory): same-plant herbal pages share slightly more words (+.028, p .043), short of the bar and mostly o

- F874 (T782): T782 (exploratory): herbal pages that ZL's notes give the same plant share slightly more words than matched page pairs, but not by the rule's bar; over 14 scored pairs in 9 genus groups (of 18 candidate pairs in 10 groups, four too close in page order) the shared-token share is +.028 above pairs matched on language and page distance (ZL p .043, bar .0125, gate passed), and IT2a's +.033 (p .025) is untestable because its gate called 4 of 20 random pair sets (limit 2); the arum group carries most of the excess (without it ZL p .20) || the gate finds sharing of about 3% of a page's words (3 words a page) and not less || script and fixture committed at 25751d2d, plan and gates at e676d77f before the full score; the draft value seen before filing (+.021, p .07 on 400 draws) recorded in plan.md; rerun here: ZL score identical || plant IDs are transcribers' guesses, many marked doubtful; pages repeat across pairs, about 10 independent groups; the observed value was seen in draft before the rule was filed; the arum group, which carries most of the excess, mixes genera: ZL's note for f27r names Asarum europaeum, not Arum (f28r reads 'Arum or Arisarum'), so one of its two scored pairs is not a same-genus pair (found in T783's audit, #386); with the unsupported pair dropped the ZL excess falls to +.023 (p .088), and without the arum group to +.015 (p .20) (T789, F880); holds when every ZL bracketed group takes its second branch (T822, F913)



## H23: num_id 1122, STRUCTURE.md line 474, token `2%`, cites F876

context: T763: the rare-glyph loader shifts over 2% of the input units of nine earlier find

- F876 (T763): T763: T328's rare-glyph loader and its copies shift more than 2% of the position-defining units in nine earlier findings, all in ZL and mostly in A: F084, F124, F159, F203, F296, F371, F373, F380 and F415; nine more carry only a secondary, window or control flag (among them F123 and F442); IT2a has no shifts under the numeric-code rule, and line openers (0.72%), line ends (0.60%) and words after a gap (0.27%) stay under the bar, while page openers shift 7.65% and A paragraph heads 6.84% || 1,110 scripts scanned, 114 direct T328 importers, 852 findings examined, 730 with a candidate producer; T760's 23 of 709 heads reproduced; T328's own head flags 23 of 712 (three extra B @ rows) || plan committed at 057d77c0 and edge-offset checks at 6238b89c before the counts; rerun here: all six audit tables identical || a shifted input does not show that a statistic or verdict moves; the static scan cannot prove which branch of a script ran; F132 and F142 link audio files absent on disk; T413d and T418 belong to T762



## H24: num_id 1123, STRUCTURE.md line 474, token `-7.8%`, cites F879

context: ory): a sheet's four pages are slightly alike in text size (-7.8%), not told apart from position in the q

- F879 (T787): T787 (exploratory): the four pages of one sheet are a little more alike in text size than pages exchanged within quire, hand, language and illustration (summed pairwise difference S 792 against a bar of 811.9, mean 858.9, -7.8%, over 26 sheets), and than pages exchanged within language and quire position (bar 1,299, mean 1,443), so by the rule the call is sheet; but the position-held null does not hold quire scale and is far wider, so the call rests on the quire-held margin, which cannot tell a sheet effect from position within the quire || A 477 against 494.6 (below), B 315 against 295.8 (not below) under the quire-held base; beside, without a gate: the four cross-leaf pairs fall below their bar (530 against 543.2) and the two same-leaf pairs do not (262 against 249.8) || plan hashed; plan, counts and all six gates committed before any observed S, every gate 20 of 20; selftest with six mutants; rerun here: score identical || the plant size (25%) was tuned on the gate; 9 of 26 sheets are alone in their quire-held stratum; text size and drawing size are not told apart; no reading gives a second sample (IT2a and GC2a share the pages and P lines); the position-held base was the coordinator's design and loses quire scale; a follow-up that compares a sheet with its neighbor sheet in the same quire (25 sheets, position held to plus or minus 1) was checked from counts and not run: a smooth position plant stays at chance (1-2 of 20), but a sheet plant is found only from about a 50% pull pooled and 75% in A and B, while T787's effect is nearer an 8% pull, so sheet and position cannot be told apart in this layout (dh170, #390)



## H25: num_id 1134, STRUCTURE.md line 474, token `13`, cites F896

context: T808: under the documented quire-13 alternatives, 19 page-adjacency finding

- F896 (T808): T808: the page-adjacency findings rest on the current page order where the archive's documented quire-13 alternatives apply; each of the two named sequences (Layfield's and Davis's, as S150 transcribes them) replaces 10 of 225 next-page pairs, only 2 of them across quire joins, and drops the same four sheets from T787's sample, so 19 findings have a physical sample over 5% under both (F198, F199, F204, F270, F271, F276, F284, F292, F294, F295, F296, F303, F305, F358, F400, F690, F706, F743, F879), plus F301 and F302 under nesting; within-page and same-quire results (F877, F893) are invariant || F296 next page 10 of 225 (under the bar) but quire joins 2 of 17; F743 facing pages 8 of 81, same leaf 0 of 86; F198 9 of 68; F199 8 of 23; F270 10 of 81; F690 9 and 8 of 15; F879 4 of 26 sheets || design approved on #411 before counts; every S150 order expanded as sequence and nesting with leaf orientation and sheet identity kept; the current nesting as negative control; F877 and F893 as invariants; rerun here: every generated file identical || S149 and S151 contact cannot rank the orders; S90's pair sets give overlap and coverage only; flags count units that move, not verdicts; T662's literal increasing-folio filter also rejects genuinely facing leaves in a reordered book



## H26: num_id 1144, STRUCTURE.md line 474, token `112`, cites F909 F910

context: re mostly the same occurrences as ZL's, 89 of 120 and 89 of 112 (F910)

- F909 (T816): T816: T790's bar from 20 shuffles moves a lot from batch to batch, so the B calls of T790 and T813 rest partly on draw noise: ZL V0 clears a fresh 20-draw bar in 23 of 25 batches and IT2a V0 in 19 of 25 (draw-dependent by the rule); against a 1,000-draw bar every B layout stays above (ZL V0 X 120 against 116.05, IT2a 112 against 110), each beyond the upper end of its bootstrap interval, and T813's only miss, V1 in ZL (X 122 against an original bar of 129.35), clears all 25 fresh batches (long bar 116.00) || ZL B 1,000-draw bars: V0 116.05, V1 116.00, V2 115.00, V3 114.00, V4 117.00; 20-draw bar 5th to 95th percentile about 107 to 121 in V0; IT2a B long bars 110.00 in every layout; K 25 batches of 20 plus one run of 1,000 per cell, 2,000 bootstrap resamples || K fixed at 25 from a timing pilot with no observed statistic; all 21 V0 outputs and the six original null arrays reproduced at seed 790 before any new draw; seeds from Random(816); rerun here: the 14 A and B draw files regenerated byte-identical || the registered calls of T790 and T813 stay as recorded; equal seeds across layouts make the comparisons dependent; the batch share measures sensitivity to the draws, not a probability for the manuscript

- F910 (T824): T824: ZL3b and IT2a build B's cross-page three-word repeats from mostly the same occurrences: 89 repeated slots have the same word triple on the same line with a shared partner on another B page in both readings, 89 of ZL's 120 (74%) and 89 of IT2a's 112 (79%), so IT2a's B excess largely re-reads ZL's rather than reaching the same total from other places || 40 common repeated strings, 90 common copies, 89 on a shared focal line, all 89 with a shared partner; A beside 34 of 48 and 34 of 40; no missing P loci; with both ends restricted to identical glyph streams and word spans, 38 shared, coverage 49 of 120 and 47 of 112, all loss from whole-line stream coverage || rule filed before running; gate and 11 fixtures committed before any cross-reading overlap; the first fixture's wrong expectation was corrected before either manuscript was loaded and its failed output kept (826a744f); T790 V0 counts and T805's B distinct counts reproduced; a broken focal-only matcher fails; rerun here: every CSV rewritten identical || descriptive concordance: the two readings share most words, so agreement is expected and is not independent replication; it does not say which slots make the excess



## H27: num_id 1145, STRUCTURE.md line 474, token `.097`, cites F901 F907

context: T806: in B, touching words lean to the same length (D +.097 ZL, +.093 IT2a), and about two thirds o

- F901 (T806): T806: in B, words that touch lean to the same length, beyond each page's mean and each line position's mean: the correlation of length residuals between neighbors is +.097 above the mean of words two and three apart in ZL and +.093 in IT2a (p .001 both), while words two or three apart barely correlate (E2 +.009 and +.008); A shows the same beside (D +.066, +.075); a tie among long touching pairs (L) is not found (p .85, .13), so words a transcriber split in two are not ruled out as the source || B pairs one apart 12,815 (ZL), 12,540 (IT2a); E1 +.095 and +.096; on pairs that never touch D p .52 and .55; 6% of words split in two gives E1 +.064 and +.075 and passes D in all 200 runs; ZL marks 1,634 doubtful spaces in B (8.0% of separators), read here as spaces || gate on exchanged words committed before the score: match arms 183 and 183 of 200 (D), 188 and 177 (L); nothing 5 and 10, drift 1 and 0, per-line preference 0 and 0, shortening along the line 9 and 10, split words for L 9 and 5, all within 20; rule amendments A1 to A3 approved before scoring; rerun here: score identical || split words make the same shape and L, meant to tell them apart, sits below zero on real text (-.024 and -.050 on pairs that never touch), so it is harder to pass than its gate showed; post hoc

- F907 (T817): T817: B's length tie between touching words survives without ZL's doubtful spaces: counting only words split by a certain space, E1 is +.067 and D +.066 (p .001) against T806's +.095 and +.097, so the 7% of pairs across a doubtful space carried about a third of the tie (post hoc), and the rest is not explained by splits ZL marked as doubtful || 11,899 of 12,815 pairs kept; doubtful spaces joined instead: E1 +.074, D +.069; IT2a all pairs +.096, +.093; beside: the same 1,634 cuts with a quarter marked certain give E1 +.023 and 0 calls of 200 || fills approved before any score; gate on exchanged words committed before the score: match across certain spaces 196 of 200, split cuts at doubtful spaces 0, nothing 0; rerun here: score identical || the split arm passes by construction; splits a transcriber read as certain spaces are invisible to this test, though a quarter of B's doubtful-space count left unmarked gives only E1 +.023; T809's T806-rule row (12,725 pairs) is a reconstruction, while T806's script uses 12,815



## H28: num_id 1146, STRUCTURE.md line 474, token `.093`, cites F901 F907

context:  in B, touching words lean to the same length (D +.097 ZL, +.093 IT2a), and about two thirds of it survi

- F901 (T806): T806: in B, words that touch lean to the same length, beyond each page's mean and each line position's mean: the correlation of length residuals between neighbors is +.097 above the mean of words two and three apart in ZL and +.093 in IT2a (p .001 both), while words two or three apart barely correlate (E2 +.009 and +.008); A shows the same beside (D +.066, +.075); a tie among long touching pairs (L) is not found (p .85, .13), so words a transcriber split in two are not ruled out as the source || B pairs one apart 12,815 (ZL), 12,540 (IT2a); E1 +.095 and +.096; on pairs that never touch D p .52 and .55; 6% of words split in two gives E1 +.064 and +.075 and passes D in all 200 runs; ZL marks 1,634 doubtful spaces in B (8.0% of separators), read here as spaces || gate on exchanged words committed before the score: match arms 183 and 183 of 200 (D), 188 and 177 (L); nothing 5 and 10, drift 1 and 0, per-line preference 0 and 0, shortening along the line 9 and 10, split words for L 9 and 5, all within 20; rule amendments A1 to A3 approved before scoring; rerun here: score identical || split words make the same shape and L, meant to tell them apart, sits below zero on real text (-.024 and -.050 on pairs that never touch), so it is harder to pass than its gate showed; post hoc

- F907 (T817): T817: B's length tie between touching words survives without ZL's doubtful spaces: counting only words split by a certain space, E1 is +.067 and D +.066 (p .001) against T806's +.095 and +.097, so the 7% of pairs across a doubtful space carried about a third of the tie (post hoc), and the rest is not explained by splits ZL marked as doubtful || 11,899 of 12,815 pairs kept; doubtful spaces joined instead: E1 +.074, D +.069; IT2a all pairs +.096, +.093; beside: the same 1,634 cuts with a quarter marked certain give E1 +.023 and 0 calls of 200 || fills approved before any score; gate on exchanged words committed before the score: match across certain spaces 196 of 200, split cuts at doubtful spaces 0, nothing 0; rerun here: score identical || the split arm passes by construction; splits a transcriber read as certain spaces are invisible to this test, though a quarter of B's doubtful-space count left unmarked gives only E1 +.023; T809's T806-rule row (12,725 pairs) is a reconstruction, while T806's script uses 12,815



## H29: num_id 1150, STRUCTURE.md line 474, token `84%`, cites F918

context: s blind splitter for the table-cipher model gets only 77 to 84% of word splits right on our own ciphers

- F918 (T814): T814 (decipherment attempt by an outside agent): the table-cipher model cannot be tested on the Voynich with this method, because its new blind splitter (seg_lift, MDL tuned on a Latin control) cannot read our own full-model ciphers: letter accuracy .07 to .21 in every cell against the .60 bar, with .77 to .84 of word splits right, below F728's 88% cliff; given the true splits the same solver reads Latin and Pliny at .97 to .99, so the barrier is segmentation; no Voynich page was decoded || T580 style, medians lift against true: Latin A .146 against .972, B .115 against .990; Pliny A .085 against .966, B .118 against .982; Italian A .096 against .176, B .120 against .154; split match .774 to .841; T535 cells stopped at 39 of 72 jobs once the T580 cells had decided || plan and stage rule approved on #417 before any solve; seg_lift tuned on the Latin control only and never shown true splits or Voynich output; Claim A dropped before running as covered by F772 (in-sample fit .10 of a control's gain); rerun here: report table checked against the raw solve log, solver not rerun || the Italian control was decoded with a Latin language model, so it fails even with true splits (.15 to .21), a design flaw of the control shared by the coordinator; it does not change the verdict, since Latin and Pliny fail too; the agent's own analysis leans weakly to no recoverable message



## H30: num_id 1193, STRUCTURE.md line 485, token `9`, cites F608 F613

context: her's run-together words split only when irregular (ratio 4-9) (F608, corrected by F613)

- F608 (T529): T529: the Voynich's one-off words that split into two common words are not run-together words like the cipher's: its slot-irregular one-off types split no more often than its slot-regular ones (ratio .95 in A, 1.09 in B), while the cipher's run-together words give 4-9; the Voynich's split share is carried by regular types (37% of A's and 41% of B's regular one-off types split, against 6-11% in the cipher), so the scribe's two-part-looking words stay inside the slot grammar || irregular/regular split ratio: Voynich A .95 (p .79), B 1.09 (p .019); cipher f .15 A 3.98-8.61, B 4.25-4.97; cipher f 0 .32-.81 || Voynich and T526 values reproduced; positive (f .15) and negative (f 0) cipher controls separate: pass (rerun here, identical) || cipher settings fitted earlier; does not exclude joined words, only joins that break the slot grammar; Correction (F613): the reading 'carried by regular types; the two-part words stay inside the slot grammar' is wrong. Irregular split types outnumber regular ones (B 854 vs 475); the Voynich splits regardless of slot regularity, while the cipher's splits concentrate in irregular types

- F613 (T541): T541: letting the cipher scribe run words together only where the joined form fits the slot grammar gives almost no joins (about 1.2% of adjacent cipher pairs qualify, against 6.8-8.2% of adjacent Voynich pairs), so split share stays at 8.8/6.0% (Voynich 41.2/33.2%) and singletons at 51.7/58.6% at every rate tried; the test's premise came from a misreading of T529: in the Voynich, one-off words split into two common words regardless of slot regularity (B: 854 irregular and 475 regular split types), so the split words are not mostly regular || f .25 verdict seeds 640-644: B misses 1, A 3; T529 ratio B .40, A .35; reader >= 99.29%; B grid split 9.5/8.5/10.0% at f .08/.15/.25 || join test off at f .08 reproduces T535 B seed 610 byte for byte; T518 and T529 values reproduced: pass (B seed 640 rescored here: misses [wordmi]) || the ratio criterion was nearly unreachable by construction (stated in the plan before the run)


