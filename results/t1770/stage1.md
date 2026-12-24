# T1770 Stage 1 list

Findings whose task's committed result files name one of the 14 texts: 79. Built by `scripts/t1770_list.py`.

## Rerun, in this order

| Finding | Task | Deciding value (committed) | Bar |
|---|---|---|---|
| F426 | T402 | Members of each group at or above V = .777: 0 of 79 languages, 0 of 34 gibberish, 0 of 3 singles; top language .579. Greek .522, Hebrew .518, sanity +.095 | A group reaches at >= 10% of members. Controls: Greek and Hebrew above the language median; sanity >= +.03 |
| F525 | T441 | Designed texts reaching: none. Korean blocks MF .831 with 510 units | Reaches if MF >= V (.774) and TPK >= .75 T (T = 2,537 / 2,681) |
| F408 | T392 | Coded halves own-first / top 3: full 77% / 86%, core 62% / 71% | A mode passes at >= 70% and >= 90% |
| F412 | T394 | Part 1: lowest median h2 at k = 15, 2.980 (German): merged consonants cannot reach | Can reach if <= 2.324 + .1; cannot if > 2.324 + .3 |
| F413 | T394 | Part 2: four cells undecided. Controls first / top 3: H 100/100 and 96/99, M 92/92 and 92/94 | Control >= 70% and >= 90%. Match needs JSD <= q95 and margin >= median margin in both transcriptions |
| F421 | T398 | Coded asymmetry within .05 of plain in 68 of 78 languages (87%): control-failed | >= 90% of languages |
| F435 | T411 | No language appears for either key or layout. Lowest D 1.09 to 1.58; control 8 of 10 | Appears if same language in both transcriptions with D <= .909. Control >= 7 of 10 |
| F519 | T443 | R .873 (ZL), .864 (IT2a); lowest natural .873; planted .741: refuted | Supported if R <= lowest natural - .05 and below both generators; refuted if R > lowest natural - .02. Control: plant <= lowest natural - .05 |
| F364 | T360 | Start agreement .31; coverage ratio Voynich 1.48, control 2.35: refuted | Survives if agreement >= .8 and ratio >= half the control's; refuted if agreement < .5 or ratio fails |
| F362 | T351 | B 200 merges Arabic share 1.11 (gain +.0832 against control +.0750), next language .20: candidate flag | Candidate if share >= .5 with a .2 lead over the next language |
| F363 | T359 | Generated gains +.0099, +.0231, +.0197; Voynich mean +.0584: candidate stands | Explained by control if any generated gain >= half the Voynich mean (.0292) |

## Listed, solver: 26

Arabic or Turkish through bible_letters, which joins words: the letter string does not change, only the 30,000-word head and tail split, and neither language sets the call. Not rerun.

| Finding | Task | Verdict | Key numbers as logged |
|---|---|---|---|
| F344 | T347 | refuted | Controls passing: word 11, rest 11, core 9, ak 0 of 32; best Voynich shares B core Croatian .21, B word Dutch .18, B word Spanish .16, A rest Dutch .14; 62 V... |
| F347 | T349 | refuted | Controls pass: word 14/16, rest 13/16, core 10/16, ak 0/32; best Voynich shares .25 (B core Croatian), .18 (B word Portuguese); partial Python run 47/72 Voyn... |
| F368 | T361 | control-failed | Latin 6%, Italian 8%, German 8%, French 12%, Spanish 13%, Portuguese 11%, Czech 8%, Polish 16%, Hungarian 11%, Croatian 9%, Dutch 13%, Greek 12%, Hebrew 9%, ... |
| F370 | T362 | undecided | Voynich A within .488 across .091 R .19; B within .813 across .146 R .18; running controls R .68-.92; word-aligned .25-.41; blind split recovers the true spl... |
| F372 | T362 | refuted | Controls readable 12/16 (Latin 9%, Polish 12%, Greek 9%, Turkish 5% failed); Hungarian and Dutch (gain <= .05) excluded by the pre-Voynich amendment, Hungari... |
| F393 | T381 | refuted | Best non-Arabic share A / B: plain .17 Polish / .20 Croatian; clean .16 Portuguese / .21 Dutch; kt .20 Hebrew / .20 Polish. Solvable controls 30, 26, 31 of 3... |
| F424 | T399 | refuted | best B 100 Hebrew .18, B 100 Dutch .15, A 100 Portuguese .13; Arabic A 200 .14, B 200 .09; 60 jobs, 30 of 32 controls solvable |
| F425 | T400 | refuted | best B 200 Latin .08, Portuguese .08, German .07; Arabic A 200 -.20, B 200 -.12; 60 jobs |
| F436 | T415 | refuted | Latin .12 / -.01; next Croatian .08; Arabic 200 .34; 30 jobs, controls 30 of 32 solvable |
| F456 | T417 | refuted | Latin .12/.22/.23; best other non-Arabic Hebrew .16, Hebrew .22, French .33; controls solvable 16/16/13 of 16; Arabic 800 .41 (artifact) |
| F469 | T416 | refuted | best non-Arabic Croatian .12, Latin .11; Arabic .37; 30 of 32 controls solvable |
| F482 | T423 | refuted | Naibbe mdl .792 (.785-.796), split match .931; closer segmenter .013; Voynich best share A Dutch .31 (gain +.072 vs control +.235), B French .24; 472 Voynich... |
| F483 | T425 | supported | Timm best Dutch .37, English .28, rest <= .07; Naibbe .792 and 16 control accuracies identical to T423 |
| F484 | T427 | undecided | Naibbe mdl median .903 (.189-.909), closer .017; controls 100% for Italian, Hungarian, Greek, Turkish, English, else 5-42% (Latin 16%, French 5%, Spanish 5%)... |
| F490 | T429 | refuted | Naibbe mdl .903 (.179-.909); controls 100% for Latin, Italian, German, Hungarian, Dutch, Greek, Turkish, English; French 25%, Portuguese 42%, Spanish 5%; Voy... |
| F510 | T428 | supported | Timm shares over the 5 solvable controls: English .04, Turkish .03, Greek .02, Italian and Hungarian lower; Naibbe mdl median .903 (.189-.909) |
| F531 | T444 | refuted | solvable 10/16 (T429 8); held-out 6/10 (bar 7); Naibbe mdl .903/.907/.909 |
| F532 | T444 | refuted | Voynich best share .05 (bar .5, lead .2); Timm .09 |
| F536 | T446 | supported | Portuguese/Polish/Croatian 100% (4M: 42/39/23); Arabic 16, Hebrew 9, Czech 6; Naibbe .907 |
| F537 | T446 | refuted | Polish B .26 / A .00; Croatian A .10 / B -.02; Portuguese B .06 / A -.02; Timm best .04 |
| F563 | T470 | control-failed | long signs 8x4M Latin .121 Italian .173; 32x16M .062/.120; letters-only 32x16M .180/1.000 |
| F574 | T474 | control-failed | control letters recovered: 4-22%; first solve 10.4 min; control phase 42.5 min at 8 workers on macmini |
| F604 | T499 | supported | letters read n 10 / n 0: Latin .974/.968, Italian .987/.976; ~70 s per solve at 16M x 32 |
| F657 | T499 | refuted | solvable controls 13 of 16 (Portuguese 18%, Hebrew 20%, Arabic 9% not); Voynich B gains +.025 to +.059, A -.023 to +.034 |
| F701 | T479 | refuted | A 12 solvable languages, Latin control 94%, Italian 100%; N = 26 variants: Voynich -.18 to +.08 |
| F772 | T538 | refuted | Naibbe mdl median .907 (.903-.909), closer .006; controls solved at 1.00 in 10 languages, unsolved Latin .46, English .28, Croatian .19, Arabic .15, Hebrew .... |

## Listed, source: 26

Replay, recount or audit of another finding. Not rerun; follows its source.

| Finding | Task | Verdict | Key numbers as logged |
|---|---|---|---|
| F730 | T648 | made | 141 statements supported as written; numbers with no logged count: item 10's 92-96%, 99% and 35% / 6.5%, the 1,391 / 2,220 word cores, the acrostic's 3 bits ... |
| F769 | T664 | exploratory | 35 claims graded; earliest sources opened back to 1951; 25 search strings |
| F790 | T646 | supported | e.g. junction z 40.0 / 123.9 (ZL 33.3 / 102.2), echo +.054 z 6.9 (ZL +.053 z 7.1), line-final m +.138 z 33.8 (ZL +.142 z 36.2), plume to next word z 6.90 (7.... |
| F833 | T734 | exploratory | A paired SE .0150 (all joined), .0140 (selective), .0199 (original, +1.48 SE); B original +2.08 SE, all joined -0.15 SE; 10c: label closing share .925 agains... |
| F855 | T757 | exploratory | as read 44 of 44 replicate; 10c's label share stays near .92 while the matched text moves above it; five shared-variant controls fail, including 11d's withhe... |
| F882 | T785 | supported | other numbers move slightly (for example F159 splittable A 46.7% against 61.8%, was 50.7% against 63.0%; F380 Macer z 2.8, was 1.3); F123, F371 and F373 prin... |
| F905 | T803 | supported | classes: backed 14; backed only at a larger size or narrower scope 2 (F772, F825); gate failed 3 (F711, F741, F791); no gate 1 (F759); gate after score 0; di... |
| F912 | T811 | supported | GC2a (T646) 38 of 42, 3 weaker, 1 contradicting (7b) by the scorer; FG2a does better on 1f, 7b and 9b and makes 4a and 11a testable; 11b's F +.083 in FG2a ag... |
| F936 | T848 | supported | about 570 (A) and 990 (B) types per cell, null sd .042 and .032; content-word rho -.14 and -.16 in A, weaker than all Bibles; Naibbe Pliny -.16 and -.19, Tim... |
| F940 | T837 | refuted | 1,205 numbers, 652 in sentences naming a finding id; parser 612 match, 32 absent, 8 conflict candidates, none confirmed; hand check 29 of 30; widened to the ... |
| F979 | T821 | supported | F361: drawing gap .041 vs .028, p .366; F790: 37 of 40 testable rows replicate, 3 weaker, 0 contradict; F822: 23 against 14.0, O/E 1.65, p .0007; F829: binom... |
| F980 | T883 | supported | T726 stops at its sample guard (643 to 759 label pairs; descriptive O/E 1.229 to 1.213); T754 expanded ZL only (GC2a's fRos lines stay in native notation), m... |
| F1067 | T981 | supported | full replay, 98 s in one process |
| F1109 | T1023 | supported | full replay, no subset; no numeric disagreement |
| F1131 | T1058 | supported | full replay of 18 rows |
| F1149 | T1063 | supported | 7 of 7 steps exit 0 |
| F1225 | T1136 | supported | full replay |
| F1257 | T1093 | supported | declared subset: GC arm, 9 of 38 ZL jobs |
| F1284 | T1204 | supported | the two scripted parts; the audit's judgments are hand-made |
| F1305 | T1212 | supported | full replay |
| F1307 | T1184 | supported | full replay |
| F1316 | T1236 | supported | replay on findings through F894 |
| F1327 | T1224 | supported | full replay |
| F1625 | T1536 | supported | 241/241 |
| F1659 | T1575 | supported | 133/133; 39/44 (89%) |
| F1772 | T1583 | supported | 164 of 164 deciding rows; F203 A gap 3.39 unrounded (T785 3.3, from printed shares); IT2a identical |

## Listed, own reader: 13

No deciding value reads bible_u words of these texts (own reader, prose, or no Bible input). Not rerun.

| Finding | Task | Verdict | Key numbers as logged |
|---|---|---|---|
| F052 | T046 | refuted | Vietnamese-tok 5/8 (same as Vietnamese) |
| F203 | T201 | undecided | one-off share, second words vs mid-line lines 2+ (length-matched, no p/f): A 17.1% vs 15.4%; B 17.6% vs 10.6%; B other first-line words 14.6%; B second words... |
| F238 | T240 | exploratory | S1 excess Voynich A +0.083, B +0.114; Tagalog +0.255, Nepali +0.121, Gaelic +0.110, Hindi +0.109, Manx +0.100, Italian +0.083, Latin +0.016; edge: Voynich A ... |
| F239 | T242 | undecided | share of Latin's (+0.1018): Q'eqchi' 107%, Thai 422%, Tagalog 262%, Barasana 118%, Cebuano 328%, Nepali 121%, Hindi 375%, Uspanteco 253%, Hungarian 87%, K'ic... |
| F526 | T441 | control-failed |  |
| F527 | T441 | exploratory | A 1.16/1.21, B 1.73/1.43; natural max A 1.05, B 1.97; merged code max A 1.00, B 1.26; Timm 1.11 |
| F528 | T441 | refuted | coined roots V .36-.42; Hildegard types .344; Enochian .324; Voynich text .777, label types .547/.539 |
| F529 | T441 | control-failed |  |
| F547 | T451 | control-failed | plants 7.47 -> 5.53 signs; stars 6.68 -> 5.53; other controls C2-C5 pass |
| F571 | T488 | control-failed | gate removes 61/540 (k<=128), 172/540 (k<=16); best triple (.20, .10, .15): Latin 10 vs 12, Arabic 8 vs 3, Tagalog 11 vs 0; planted band ratios 1.7-5.4 vs Vo... |
| F735 | T508 | control-failed | best single-language separation 1-7 survivors (bar 12); closest tolerance margin -11 (bar 0); on the Voynich 97-99% of short-range repeats fall in the most f... |
| F741 | T458 | refuted | signatures at 1,000 words: generator 3 of 4, Voynich 4 of 4; Bibles reach 3 or more in 11 of 12; the classifier cannot be trained at 1,000 words (no gibberis... |
| F1072 | T974 | undecided | C: ZL3b-B -0.7055, IT2a-B -0.6777, ZL3b-A -0.2327, IT2a-A -0.1795; natural range -0.685 to +0.196 (28 texts); flatten plant 866/842 against bar 827 |

## Listed, selection: 3

bible_u only picks the languages; the words come from the script's own mark-stripping reader. Not rerun.

| Finding | Task | Verdict | Key numbers as logged |
|---|---|---|---|
| F1847 | T1768 | supported | 2 of 78 at or above .40 (Malagasy +.489, Barasana +.410; Dinka +.380 next); median +.106; Coptic +.138, Latin +.111 (not counted); re-cut control 5/5 at +.99... |
| F1848 | T1767 | refuted | rho +0.022, one-sided p .42; forecast 991/1000; controls passed (shuffled Latin J +0.0002, planted +0.0798); two runs byte-identical; Voynich J +.198 ZL3b, +... |
| F1850 | T1769 | supported | E_start ZL3b +.768, IT2a +.763 against the largest counted language +.473 (Shona); positive control (prefixed Latin, token-level) +.615, negative control -.0... |
