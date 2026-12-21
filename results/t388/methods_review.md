# T388: methods audit

Issue nmoinvaz/voynich-log#31. Log at f2489bd (scripts, tasks.csv, findings.csv, STRUCTURE.md through T387), archive at 816e49d8. Written 2026-12-20.

The question: where is our testing method weaker than published, validated practice? What follows is a critical read, not a defence. Two cheap sizing checks were run to rank gaps (`checks/`, exploratory). No log, script or STRUCTURE file was changed.

Contents: 1 the test map (part 1, posted at 16d356d), 2 our practice against best practice, 3 gaps ranked by risk, 4 panel texts and generators for #32, 5 sources.

## 1. How each STRUCTURE.md item was established

Read from `scripts/` at f2489bd. Line numbers are in `scripts/`. "Whole text" means all A or all B paragraph lines of ZL.

### 1.1 Test design

| Item | Tasks → findings | Statistic | Null: what moves, at what level | Positive control | Negative control / comparator | Threshold |
|---|---|---|---|---|---|---|
| 1 Three parts | T218→F216, T219→F217, T225→F223 | MI excess of adjacent in-line word pairs after cutting a glyphs from the start and b from the end; T219 as ratio to whole words | Second word of each pair shuffled over the **whole text** (`mx.py:213-218`, 5 reps in T219, 3 in T225); T219 subsamples 4,000 pairs x 10 | T225: model 4 (start adapts) must pick a1b0: pass. None for "both ends adapt" | T225: Latin poured must pick a0b0: pass. T219: Latin both-off ≤ 1.1; Timm reference | T219: both-off ≥ first-off + .3 in A and B. T225: argmax of 9 cells, no margin (B a1b1 beats a1b0 by .004; A ties) |
| 2 Junction | T045→F049, T066→F062, T216/T217→F214/F215, T325/T327→F325 | MI(last glyph, next first glyph) z; same-glyph O/E | Right word permuted among words of the **same line and place class** (first/second/mid/last), self pairs avoided, 200 perms (`t327_oddity_screen2.py:21`, `t325_oddity_screen.py:84-91`). T045: words shuffled within page, 5 reps, no z | Planted rhyme (25%) z 23.9/34.2; planted right-margin avoidance: pass | 3 slot shuffles + line-style shuffle, ≤ 3 odd cells of 8 texts: 2, pass. Pliny poured with the same words per line (`t325_oddity_screen.py:162-171`) | Odd cell: E ≥ 5, \|z\| ≥ 4, outside all 200 null values (`t325_oddity_screen.py:12`) |
| 3 First glyph first | T333→F328 (premise, exploratory), T334→F329, T335→F330 | Conditional MI z: end→F given rest, end→rest given F, end→core given F | Next word permuted among in-line pairs with the **same paragraph, line class and conditioning value**, 100 perms (`t335_left_to_right.py:75-92`, `t331_edge_chained.py:75-103`) | β recovery on generated English (fits the generator, not the direction statistic) | None for the direction statistic. Contrast is model vs model: content-first T334 (28.4) vs left-to-right T335 (3.4) vs Voynich (5.7) in B | Models: scorecard and oddity misses, tolerance max(3, .3\|t\|) per z item (`t331_edge_chained.py:129`). The Voynich direction numbers have no rule of their own |
| 4 Stops at pen jumps | T327→F325 (break), T328→F337 (stem gap), T329/T332→F326/F356 (under the margin glyph), T330→F339, T355/T357→F351/F353, T380→F389 | Junction MI z on gap or break pairs against matched samples of in-line and break pairs; same-glyph O/E | Right glyph permuted within **(page, right word last in line)**, 200 perms (`t328_gap_junction.py:47-58`); 200 matched reference samples by page (`:74-83`, refilled with replacement when a page runs short) | T328: references must separate (space 5th pct > break 95th pct), not a planted gap. T332: planted junction under a glued glyph z 4.99. T380: Latin across breaks z 5.5, planted M | T332: 5 scrambled, ≤ 1 at z ≥ 3: pass. T380: none beyond planted | T328: gap z vs matched percentiles. T332: z ≥ 3. T380: z < 2 refuted |
| 5 Openings carry no message | T316→F319, T318→F321, T326→F324; acrostic capacity premise after T316–T319 | MI(opening glyph, top 7 + other; glyph counts of words 3–5), combined z = (zA+zB)/√2 | Opening labels permuted among lines of the **same page and last-line flag**, 1000 perms (`t326_opening_key.py:25-50`). T316: lines shuffled within paragraph (`t316_acrostic.py:45-52`) | Planted line key (glyph swaps keyed by opening) z 25.9/29.6; single k/t swap 10.5: pass | Latin poured; openings redrawn within page, 5 seeds: 0/6 ≥ 3, pass | Combined z ≥ 3. Capacity premise: an entropy comparison (3 bits vs 3.97), no null |
| 6 Vertical echo | T343/T348/T355/T356 (null let a word sit under itself) → T357→F353, T358→F354, T371→F381 | O/E same first glyph with the word straight above (by glyph offset); peak = O/E(d=0) − mean O/E(d=±2) | Lower glyph permuted within **(page, fifth of the line, line-parity class)**, no self matches, 1000 perms (`t357_null_audit.py:24-29, 55-69`) | None planted in T358. T371 later injected echoes at p .0177 into Latin and T331: detected | Latin, Italian, German Bible poured into Voynich lines; T331 generator A/B seeds 7–9 | Peak ≥ .05 with d=0 z ≥ 4 and every control < half the peak. Voynich .053 |
| 7 Word is one unit | T362→F370 (premise), T367→F375, T368/T369→F377 | Ratios of excess MI (end-start, end-end, start-start) to within-word excess MI after a blind EM split into top-40 row and column parts | Partner shuffled over the **whole layout**, 20 perms (`t362_square.py:17, 88-94`, used by `t367_word_profile.py:16-24`). T369 only: within page | Letter-pair codes (T362): running R .68–.92, word-aligned .25–.41 | Latin, Italian, German Bible poured, 3 offsets each (one genre) | Each ratio inside natural range x1.5 → word-like; any outside x2 → not |
| 8 m = r at line end | T375→F383/F388/F391, T377→F385 | Centered excess share of each last glyph at line end, given the head (word minus last glyph); z | Position labels (in-line, line end, gap) permuted **among tokens with the same head**, whole text, 500 perms (`t375_final_forms.py:27-44, 52-63`) | Latin poured with line-final m written M: found, paired, undo 40% → 87% | Plain Latin poured: no form | Excess ≥ .02 at z ≥ 5; stems per form z ≥ 3 (rule corrected after first run, F391) |

### 1.2 Replication and panel readiness (#32)

| Item | IT2a replication | Core function and input | Runs on poured text? |
|---|---|---|---|
| 1 | Not run: `zl_lines` hardcodes ZL (`t130_133.py:12`) | `t219_core.ratios(T)`, `t225_grid.grid(T)`; S format (pages → paragraphs → lines → glyph tuples, `scorecard.structure`) | Yes: `scorecard.wrap_into(stream, skeleton(V), scale)` (greedy wrap by width; keeps paragraph token counts, not exact breaks) |
| 2 | Screen ZL only. In-line junction reappears in IT2a in T328 (space median 8.7) and T380 (15.4/18.0): yes, indirectly | `t325_oddity_screen.screen(paras, seed)`; P format (dicts with page, sec, lines) | Yes: `t325_oddity_screen.latin(paras, words, start)` (exact words per line) |
| 3 | Not run | `t335_left_to_right.sep(paras, seed)`; P format | Yes, same pour |
| 4 | T328 yes (1.18). T380 Voynich rows match, control failed by rounding (2.98 < 3). T332, T330 not run. T357 margin yes (.54) | `t328_gap_junction.lines(path)` → `pairs(L)` → `z(P, r)`; L format (layout, page, words, gap flags, paragraph start/end) | Yes: `t356_vertical_word.pour(L, words)` keeps gap flags. A poured text runs on across gaps and breaks, so it is a negative control only |
| 5 | Not run (T357 has the margin avoidance in IT2a) | `t326_opening_key.test(paras, anchor, window, minw, seed)`; P format | Yes |
| 6 | Undecided: German control peak .035 > half of .053 | `t358_vertical_echo.measure(L, r)`; L format | Yes: `t356.pour` |
| 7 | Not run | `t367_word_profile.profile(units, rnd)`; P format | Yes: `t367_word_profile.pour` |
| 8 | Yes: z 34 (line end), 16.3 (paragraph end) | `t375_final_forms.side(tokens(L, "end"), r, nperm)`; L format via `t374_end_knows.tokens` | Yes: `t356.pour` |

### 1.3 Notes for the panel

- Every loader except the `t328` family reads ZL only: `vx.py:29`, `t130_133.py:12`. Items 1, 3, 5 and 7 have never run on IT2a.
- The loaders drop any word with a non-`[a-z]` glyph (293 of 35,030 ZL paragraph tokens, 0.8%; IT2a 0.2%) and join its neighbours as if adjacent (`t130_133.py:20`, `vx.py:38`). Uncertain spaces (`,`) become word breaks (`t130_133.py:19`). Stem gaps (`<->`) become ordinary spaces in the S and P formats (`t130_133.py:17`), so their in-line pairs include gap pairs.
- Three pour functions differ in fidelity: `t325.latin` and `t356.pour` keep exact words per line, `wrap_into` re-wraps by width. A panel text should go through the pour that matches each test's format.
- The nulls differ by item: whole text (1, 7, 8), page (4, 5, 6), line (2), paragraph and line class (3). Items 1 and 7 still use the whole-text shuffle that T369 showed lets page-level drift in.
- z is read as strength in places. F325 calls the junction "2–3x Latin's strength" from z 33/13 and 102/26; at equal pair counts the excess in bits is 4x (A) and 9x (B) Pliny's (check c2). A and B z values also differ by sample size (9.6k vs 20.5k pairs). Compare bits or O/E with an interval; keep z for the test.

## 2. Our practice against best practice

"Read" sources are listed in section 5 with what was read. Anything marked *not read* is known only through the citing source named.

| Topic | Best practice (source) | Ours | Gap |
|---|---|---|---|
| Showing a statistic separates kinds of text | Calibrate on a large sample of known linguistic and non-linguistic systems and show better-than-chance accuracy before applying it to an unknown one. Random controls must not be "random and equiprobable": a Zipfian source with independent bigrams mimics Rao et al.'s "linguistic" curve, and dice rolls pass Lee et al.'s writing test (Sproat 2010). Sproat 2014 extends this to more corpora and finds a repetition measure that works (*not read*: abstract and supplement description only) | Each test has 0–3 planted positives and 1–6 negatives. Natural references are Bible translations and Pliny poured into Voynich lines. No test has a measured false-positive rate over many known texts | Large. Each item's verdict rests on a handful of references (section 3, gap 1) |
| Realistic negative controls | Human-made meaningless text overlaps the Voynich on 41 of 42 metrics, and a random forest puts all five Voynich samples (three transcriptions, two Currier subsets) on the gibberish side, with low confidence (Gaskell & Bowern 2022). A list of botanical records has more edge-glyph information than the Voynich (.322 vs .197 bits) and more one-edit neighbours (2.57 vs 1.12); a Naibbe cipher and a self-citation generator both reach almost none (.006–.009 bits) (Rozanova & Temerev 2026) | Negatives: within-text shuffles, poured Bible/Pliny, the Timm generator flattened (`vx.py:56-58`) and re-cut into 300-word pages (T045) or the Voynich A layout (T219, T225), and generators fit to the Voynich (T331, T335). No human gibberish, no catalogue or list text, no Timm text in its own lines | Large for items 2, 6, 7 |
| Shuffle level | Within-line shuffles for line-edge glyphs and edge-glyph order (Reddy & Knight 2011; Rozanova & Temerev 2026: 88–93% of edge information destroyed). Whole-text shuffles for keywords, where section-level clustering is the signal (Montemurro & Zanette 2013). Words recur in bursts, so a whole-text shuffle scores clustering as order (Altmann et al. 2009) | Chosen per test: line (2), paragraph and line class (3), page (4, 5, 6), whole text (1, 7, 8). The shared helpers `mx.pair_excess` and `t362.excess_mi` shuffle over the whole text | Medium: items 1 and 7 (gap 5). T369 and check c1 show page drift inflates both |
| Uncertainty across clusters | Lines on a page, bifolio and quire share production context, so intervals resample the 16 quires and are checked leave-one-quire-out (Rozanova & Temerev 2026). Gaskell & Bowern draw 100 random 200-word excerpts per document | Permutation z only. Tokens are exchangeable within strata; no interval for the effect; no quire-level check | Large (gap 3) |
| Effect size and length | Report bits and share of entropy (Rozanova & Temerev 2026); compare equal-length samples (Montemurro & Zanette 2013; Gaskell & Bowern 2022); entropy-type estimates on heavy-tailed word counts have bias and noise that shrink slower than 1/N (Gerlach et al. 2016) | Poured references match pair counts by construction (good). But z is read as strength (F325 "2–3x Latin" from z ratios; bits give 4x and 9x, check c2) and A and B z values differ by sample size. Word-level MI cells are compared at unequal N (T225) and unequal coverage (T367: 67% vs 42–57%) | Medium (gaps 3, 10) |
| Many tests on one manuscript | Control the false discovery rate over the family of tests (Benjamini & Hochberg 1995). Forking paths arise without fishing whenever analysis details depend on the data; follow an exploratory study with a confirmatory one on fresh data with a fixed protocol, or analyse all comparisons (Gelman & Loken 2013). Reused holdouts lose validity unless access is controlled (Dwork et al. 2015). Pre-specify equivalence margins (Rozanova & Temerev 2026: ±.05) | 394 findings in four days (287 on 12-18), 80 supported, no correction. Rules are written before runs, and changes are disclosed (15 task rules, 39 findings). Line-to-line glyph tests ran in a series of seven on the same pages (T343, T348, T355, T356, T357, T358, T371). Every item used all pages, so nothing is held out | Large (gap 2). Disclosure is good practice; it does not restore the error rate |
| Two transcriptions | Treat several transcriptions as a distribution of possible readings (Gaskell & Bowern 2022: five transcriptions or subsets; Lindemann & Bowern 2020: three systems). Transliterations agree on 97–98.5% of characters, yet the hapax share runs 14–20% depending on the file and on how uncertain spaces are read (Zandbergen 2022). Uncertain separators behave like word-internal junctures and are physically narrower (AUC .905 from image coordinates); merging them lowers edge information from .197 to .162 bits (Rozanova & Temerev 2026) | ZL primary, IT2a "replication" for the t328 family only (items 4, 6, 8). Items 1, 3, 5, 7 never ran on IT2a. Uncertain spaces count as spaces. Unreadable words are dropped and their neighbours joined (0.8% of ZL tokens) | Medium (gap 6). IT2a guards against reader error, not sampling error: both read the same marks |
| Decipherment claims | Generate test ciphers with known keys, report accuracy against cipher length, and diagnose search error against model error (Knight et al. 2006; Ravi & Knight 2008, 2011). Validate language identification on the cipher class used: 97% on 380 languages for monoalphabetic ciphers (Hauer & Kondrak 2016). A result outside the validated class is not covered: their Voynich run assumes substitution plus anagram | Every solver run has coded controls per language and design; scores are a share of the control's gain; failed controls are not scored (T347–T372). Matches best practice | Small. Keep it |
| Absence claims | Pre-specified equivalence margin and an interval (Rozanova & Temerev 2026) | Matched reference samples show power (T328: in-line 5th percentile 6.6). T326 shows power for glyph-swap keys only. No margin stated | Medium (gap 8) |
| Scribal hands | Five hands by paleography (Davis 2022); corpora partitioned by hand (Lindemann & Bowern 2020) | ZL carries `$H` (pages: 113, 46, 33, 27, 7 for hands 1–5); only T065 uses it. Strata use Currier A/B | Small to medium (gap 9) |
| Prior work | Feaster 2022 and Rozanova & Temerev 2026 cite earlier observations before testing them | STRUCTURE.md credits Smith (2016) for item 8 only | Medium for credibility (gap 4) |
| Generative models | Calibrate on held-out quires (Rozanova & Temerev 2026 learn units on 15 quires, score the 16th) | T331/T335 tables and join ratios come from the Voynich and are scored on the same pages | Medium for item 3 (gap 7) |

## 3. Gaps ranked by risk

Risk means how likely the gap is to change a STRUCTURE.md verdict or its reading. Cost is for the change, not for rerunning everything.

| Rank | Gap | Items at risk | Change | Cost |
|---:|---|---|---|---|
| 1 | No measured false-positive rate; negatives too easy or fit to the Voynich | 2, 6, 7; the "language-like" readings of all | Run every item's core function on the #32 panel (section 4) and report the share of known texts that pass each rule | About a day to wire up; minutes of compute per text |
| 2 | Multiplicity and adaptive rules over one fixed manuscript | 6, 8 (borderline); all "supported" rows | Question registry, BH (or BY) over the family at each update, rule hash frozen before a run, reserved quires for new claims | Hours; reserved quires cost a third of the data for new claims |
| 3 | No cluster-level uncertainty; z read as strength | 1, 6, 8; every A-vs-B comparison | Quire bootstrap and leave-one-quire-out for each item; report bits or O/E with an interval | A shared wrapper (~50 lines); 1,000 draws per item |
| 4 | Prior work not credited | 1, 2, 4, 6, 8 | A "Prior work" line per item; a literature search before any structural finding is logged as supported | 2 hours now, ~10 minutes per finding |
| 5 | Whole-text shuffles in shared helpers | 1, 7 | Make within-page the default in `mx.pair_excess` and `t362.excess_mi`; rerun T219, T225, T367 | Minutes of compute |
| 6 | One transcription and one segmentation | 1, 3, 5, 7 (never on IT2a); 2 (uncertain spaces) | Transcription and space-mode arguments in the loaders; break adjacency at dropped words; count agreement as robustness, not replication | An hour of code; reruns are cheap |
| 7 | Model claims scored on the data they were fit to | 3, "Best models" | Fit tables on half the quires, score on the other half; reword item 3 as a model comparison | Half a day |
| 8 | Absence claims without an equivalence margin | 4, 5, stem part of 8, many "Ruled out" rows | State the smallest effect that matters and rule out only when the interval's upper bound is below it | Low |
| 9 | Scribal hand not in the strata | 6 ("mostly B"), 2, 8 | Add `$H` to strata; report per hand | Low |
| 10 | Word-level MI at unequal N and coverage | 1, 7 | Subsample to equal pairs and equal table coverage | Low |

### Gap 1: no measured false-positive rate

Sproat's (2010) point applies to every item here: a statistic counts as evidence only after it has been shown to separate known kinds of text. Our rules are fixed and have planted positives, which is good. But the negatives are few. Most are Bible translations or Pliny poured into Voynich lines, and the generators are fit to the Voynich itself. The texts most likely to fool our tests have never been run:

- **Catalogues and lists.** Rozanova & Temerev (2026) find Linnaeus's species records carry more edge-glyph information than the Voynich (.322 vs .197 bits) and more one-edit neighbours (2.57 vs 1.12 shuffled ratio). A herbal or recipe catalogue could pass items 2 and 6 as a scribe-free text.
- **Human gibberish.** Gaskell & Bowern's (2022) volunteers produced text with line and position biases, repeats, and positive word-length autocorrelation, like the Voynich. Their samples are short (1–3 pages), so they suit pooled or per-sample tests only.
- **The self-citation generator in its own lines.** The archive's Timm text has 1,200 lines on 29-line pages and copies from the same page (`voynich_phase6/data/timm_generated_text.txt` header). `vx.timm()` drops the lines, so no Timm control ever kept the line structure its copying depends on. It is the obvious competitor for item 6: Timm (2014) reported similar words above each other "twice as often" as side by side.

This is also the archive's own rule: AGENTS.md asks for "a realistic competing mechanism" in every new experiment.

Change: for each item, run the core function (section 1.2) on every panel text, in the Voynich layout and, where the source has real lines, in its own. Report the Voynich's rank and the share of panel texts the rule calls positive. A rule that fires on more than 1 in 20 texts with no plaintext and no scribal habit behind it is not evidence for that reading.

### Gap 2: multiplicity and adaptive rules

The log is honest: rules are written before runs, peeks are disclosed (15 task rules, 39 findings), and corrections are logged (F388, F391, F353). But disclosure does not restore an error rate. Gelman & Loken (2013) show that forking paths need no fishing: it is enough that the details of the analysis depend on the data. Here, 394 findings were logged in four days and 80 are "supported", with no family-wise or FDR control (Benjamini & Hochberg 1995). Several items sit at their bars: item 6's peak is .053 against .05 and undecided on IT2a; stem recurrence in item 8 is z 2.6 against 3. The line-to-line glyph question was tested in a series of seven (T343, T348, T355, T356, T357, T358, T371) on the same pages, four of them with a null T357 later found biased.

Changes:

1. Give each task a question id. Count every look at a question, including control-failed and corrected runs.
2. At each STRUCTURE.md update, compute a permutation p for each supported claim and apply BH at q = .05 over all tests logged for the program. Benjamini–Yekutieli covers arbitrary dependence (*not read*). Claims that fail become "exploratory".
3. Commit the rule before the run and record the hash in `tasks.csv`. The script refuses to score the Voynich without it.
4. For new claims, reserve quires now, as AGENTS.md already requires ("untouched evaluation units"). Split the quires once by a recorded seed into exploration and confirmation sets, and open the confirmation set only for a pre-registered final run. Dwork et al. (2015) show why a holdout reused freely stops being one. Items 1–8 have seen every page; they can only be checked for robustness (gaps 3, 5, 6), not confirmed.

### Gap 3: no cluster-level uncertainty; z read as strength

All nulls permute tokens within strata, so each z treats pairs as exchangeable. Lines on the same page or quire share scribe, exemplar and topic. Rozanova & Temerev (2026) therefore bootstrap the 16 quires and rerun leave-one-quire-out; we do neither. Two consequences:

- **No interval on effects that decide verdicts.** In T225 the cells that decide the "three parts" pick differ by .004 (B) or tie (A). Under a within-page null they differ by .005–.02 bits (check c1), with no interval.
- **z read as strength.** F325's "2–3x Latin's strength" is a ratio of z values; in bits the in-line junction is 4x (A) and 9x (B) Pliny's at equal pair counts (check c2). A-versus-B comparisons in z mix effect with sample size (9.6k vs 20.5k pairs).

Change: a wrapper that resamples quires with replacement (1,000 draws) and drops each quire in turn, around each item's core statistic. Report the effect (bits, O/E, peak) with its 95% interval. Decide picks and contrasts by the interval, for example "a1b1 above a1b0 in at least 95% of draws".

### Gap 4: prior work not credited

Several items restate published or circulated observations. The project already knew some of them (T045 cites Rozanova & Temerev via `docs/VEILLE_2026-12.md`), but STRUCTURE.md does not say so.

| Item | Earlier work |
|---|---|
| 1, 3 (word structure) | Tiltman 1967 (roots and suffixes) and Stolfi (prefix–midfix–suffix, then core–mantle–crust), both via Reddy & Knight 2011; Zattera 2022 (12 slots, read). Our item asks which part carries the links to neighbours, which these do not test, but the three-part split itself is old |
| 2 (junction) | Currier 1976 (*not read*; cited for it by Rozanova & Temerev 2026); Smith & Ponzi 2019, "Glyph combinations across word breaks" (*not read*; summarized by Feaster 2022, including y.q and n.q); Rozanova & Temerev 2026 (0.197 bits, y→q, both languages); Parisel 2026a (*not read*; 0.23 bits per Rozanova & Temerev) |
| 4 (line-break reset) | Rozanova & Temerev 2026, Table 5: across continuation line breaks the boundary association index is −.036, at the independent-pair level. Currier's "the line is a functional entity" (via Reddy & Knight 2011) |
| Page facts (uncertain spaces) | Rozanova & Temerev 2026: uncertain separators score .494 on an index where within-word pairs score 1 and independent pairs 0 (certain separators .029), and are physically narrower (AUC .905) |
| 6 (vertical echo) | Timm 2014: similar words occur above each other twice as often as side by side |
| 8 (line-final m) | Timm 2014: 62% of m are line-final; Smith 2016 (credited); Bowern & Lindemann 2021 on -iin (*not read*) |

What looks new in our work is the gap test (T328: the junction also stops at stem gaps), the margin-glyph rule (T330), and the m-for-r deficit pattern given the head (T375). These too need a search before they are called new.

### Gap 5: whole-text shuffles in shared helpers

`mx.pair_excess` (`mx.py:213-218`) and `t362.excess_mi` (`t362_square.py:88-94`) shuffle partners over the whole text. Words cluster by page (Altmann et al. 2009 on bursts; T369 here), so part of every "excess" is page drift. Check c1 reruns T225 with partners shuffled within page: the pick holds (A a2b1, B a1b1), but A's excess falls about 45% (.142 → .080). T367's end-start and start-start ratios were never rerun under T369's within-page null.

The position-in-line concern from Feaster (2022), that glyph preferences by place in the line can make word-break pairs look coupled, does not explain the junction. With each right-hand word kept at its tenth of the line and its page, the junction excess grows (A .099 → .123 bits, B .209 → .242; check c2). Keep that null as a robustness row.

Change: default both helpers to within-page partners (an argument for the old behaviour), and rerun T219, T225 and T367.

### Gap 6: one transcription and one segmentation

`vx.lines` and `t130_133.zl_lines` hardcode ZL (`vx.py:29`, `t130_133.py:12`). So items 1, 3, 5 and 7 have never run on IT2a. The loaders also:

- treat uncertain spaces (`,`) as word breaks (`t130_133.py:19`), although they behave like word-internal junctures (Rozanova & Temerev 2026; STRUCTURE "about 42% ... behave as joins");
- drop words with an unreadable glyph and join their neighbours (`t130_133.py:20`), 0.8% of ZL tokens;
- turn stem gaps into spaces in the S and P formats (`t130_133.py:17`).

On "two transcriptions": ZL and IT2a are two readings of the same ink. Their agreement shows a result is not one reader's error. It is not a second sample, and it does not test sampling error or overfitting. Zandbergen (2022) gives the scale of reader disagreement: 97–98.5% character correspondence, but hapax shares from 14% to 20% depending on file and space handling. Gaskell & Bowern (2022) and Lindemann & Bowern (2020) treat the transcriptions as a range of possible texts.

Change: give the loaders a transcription argument and a space mode (all spaces, certain only, uncertain merged). Break adjacency where a word was dropped. Report each item on ZL-all, ZL-certain and IT2a, and call agreement "robust to reading" rather than "replicated".

### Gap 7: model claims scored on their own fitting data

Item 3 ("first glyph chosen first") rests on model comparison: T335 fits the conditional pattern better than T334. Both build their tables and join ratios from the Voynich and are scored on the same pages, with β tuned on one seed. The Voynich's own end → rest given first glyph is z 5.1 in B, so "only through the first glyph" says more than was measured.

Change: fit tables on half the quires and score on the other half, as Rozanova & Temerev do for learned units. Reword item 3: "of three generators tried, the left-to-right one fits the conditional pattern best."

### Gap 8: absence claims without an equivalence margin

"The junction stops", "openings carry no message", "m does not recur before stems" and many "Ruled out" rows rest on a statistic below a bar. T328's matched references show power, which is the right idea. But no item states the smallest effect it would have to rule out. T326's power covers glyph-swap keys only (its caveat says a key that changes word choice would be missed). Rozanova & Temerev pre-specify a ±.05 equivalence margin.

Change: for each absence claim, state the smallest effect that would matter (for example, a gap junction of at least a quarter of the in-line excess). Call it absent only when the upper bound of the bootstrap interval (gap 3) is below that.

### Gap 9: scribal hand not in the strata

Davis (2022) identifies five hands; ZL headers carry them as `$H` (113, 46, 33, 27 and 7 pages for hands 1–5). Strata and splits use only Currier A/B. Effects "mostly in B" (item 6) or differing by layout may be hand effects. Change: add `$H` to the null strata and report each item per hand where n allows.

### Gap 10: word-level MI at unequal N and coverage

Word-level MI and entropy on heavy-tailed counts carry bias and noise that shrink slower than 1/N (Gerlach et al. 2016). Subtracting a shuffled baseline removes much of the bias, but T225 compares cells across texts with different pair counts. T367's table covers 67% of Voynich tokens against 42–57% of natural words, so the pooled OTHER class differs. Change: subsample to equal pairs and equal coverage before comparing.

### Smaller points

- "Ruled out": T229's "all raise entropy" covers six period ciphers with uniform homophone choice and uniform 10% nulls. Bowern & Gaskell (2022) find bigraph encodings and some patterned nulls lower conditional entropy to Voynich levels. The row should name its scope.
- Item 7's "like natural words" uses one genre (three Bible translations) for the natural range. Rozanova & Temerev find the reverse hierarchy in the Voynich: order sits at the edges (edge-to-identity ratio 2.9 vs .10–.24 in prose). The two statistics differ, but the panel should run both.
- Line-final forms (item 8) could be partly a reading effect where the margin crowds the glyphs; both transcriptions read the same crowded ink. Glyph bounding boxes (as used by Rozanova & Temerev for spaces) would test it. Low priority.

## 4. Reference texts and generators for the panel (#32)

Each entry says what it can calibrate. "Own lines" means the source keeps real line breaks, so line-level tests (items 4, 5, 6, 8) can run on its own layout, not just poured into Voynich lines. Paths under `dl/` are `/Users/nathan/Source/voynich-log/dl` (gitignored); `archive/` is `/Users/nathan/Source/voynich-research`.

### 4.1 Already on disk

| Text or generator | Kind | Calibrates | Location | Notes |
|---|---|---|---|---|
| Bible, 110 languages | Prose translation, one genre | All items; the current natural baseline | `dl/bible/*.xml` | Loaded by `vx.bible`, `t227_228.bible_u` |
| Pliny, *Naturalis historia* 20–27 | Latin botanical prose | 2, 4, 7, 8 | `dl/pliny` | CC BY-SA 4.0 (SOURCE.md) |
| Dioscorides | Greek herbal | 1, 7, 8 (word-final ς kept by `clean`: a real positional form) | `dl/dioscorides/dioscorides.xml` | 17,065 ς |
| Herodotus | Greek prose | 2, 7 | `dl/herodotus/herodotus.xml` | |
| Hebrew Bible (WLC) | Abjad with five word-final letter forms | 8 (positional-form detector, word end) | `dl/oshb/oshb.zip`; `scripts/plain_heb.txt` | Pinned by S118 |
| Apicius | Latin recipes, list-like | 2, 6, 7 (catalogue-type control) | `dl/apicius/*.shtml` | HTML, needs a reader |
| *Regimen sanitatis* | Latin medical verse | 4, 5 (line = verse) | `dl/regimen/*.HTM` (106 files) | Used by T387 |
| Dante, *Commedia* | Italian verse, own lines | 4, 5, 6 (true line units, rhyme) | `dl/verse/dante.txt` | Gutenberg header to strip |
| Latin hymns | Verse | 4, 5 | `dl/verse/hymni.html` | |
| *Liber iuratus*, *Ars notoria* | Latin magic, formulaic | 6, 7 (repetition, invocation) | `dl/magic/*.htm` | |
| Astrolabe rete tables | Star-name lists | 2, 6 (catalogue-type) | `dl/astrolabe/*.html` | Small |
| Cantus chant | Music (non-linguistic sequence) | Negative for every "language-like" reading | `dl/cantus` | Volpiano; `mx.chant_text` |
| Basse danse | Dance notation (non-linguistic) | Same | `dl/bassedanse/brussels.html` | Small |
| Timm & Schinner generator output | Self-citation, own lines and 29-line pages, copies from the same page | 2, 4, 6 (strongest competitor for the echo) | `archive/voynich_phase6/data/timm_generated_text.txt` (1,200 lines, 10,832 words) | Must be loaded with its lines, not through `vx.timm()` |
| Naibbe ciphertext and tables | Verbose homophonic cipher | 1, 2, 3, 7 | `archive/voynich_20261028/controls/generated/naibbe_ciphertext.txt`, `controls/references/naibbe_tables.csv`; `results/naibbe/sr_*` | Rozanova & Temerev find it has almost no edge coupling |
| Markov surrogates | Glyph-level order-k | Junction and entropy floors | `archive/voynich_phase19/data/markov_models.json`; `scripts/noise_sur.py` | Fit to the Voynich: use as a floor, not an independent text |
| Period ciphers (T229) | Substitution, Mantua, nulls, Lavinde, Tranchedino, abbreviation | 1, 2, 7, 8 | `scripts/t229_period.py`; `scripts/classical.py` | Decrypt-checked |
| Model 3, model 4 | Planted junction (start glyph adapts) | Positive controls for 1, 2, 3 | `scripts/t213_model3.py` (`Junction`), `scripts/t215_217_218.py` (`Model4`) | |
| T331, T335, T336 | Voynich-fit generators | Model rows only | `scripts/t331_edge_chained.py`, `t335_left_to_right.py`, `t336_family_homophones.py` | Not independent negatives: built from the Voynich |

Not usable: `dl/stars/try.out` is an error page; `dl/x_bttp` and `dl/x_chant` are social posts.

### 4.2 To fetch

| Text or generator | Kind | Calibrates | Source | Terms and caveats |
|---|---|---|---|---|
| Gaskell & Bowern gibberish (42 samples) and their 75 meaningful texts | Human-made meaningless text with line breaks; comparison corpus with original lines where possible | 2, 4, 5, 6, 8; the gibberish hypothesis | github.com/danielgaskell/voynich, `data/gibberish_transcriptions.zip`, `data/meaningful.zip` | No license file: local analysis only, nothing committed. Samples are 1–3 pages; pool them or use per-sample statistics |
| Yale historical corpus | 18 medieval texts; diplomatic and normalized pairs (Codex Wormianus, Necrologium Lundense, Napier casebooks); Steganographia, Picatrix, Secretum secretorum | 8 (word-final ſ/s, ꝛ, abbreviation marks), 1, 7 | github.com/chirila/Voynich-public, `Corpora/Historical_texts` | No license file. The diplomatic copies checked have line breaks flattened (Codex Wormianus is one line), so word-level forms only |
| Menota diplomatic XML | Old Norse manuscripts with `<lb/>` and abbreviations | 4, 8 (line-end forms in a real scribal text) | clarino.uib.no/menota (source of the Yale Codex Wormianus) | Terms to check |
| CATMuS Medieval | 160,000+ graphemic line transcriptions, 200+ manuscripts, 8th–16th c. | 8, 4 | huggingface.co/datasets/CATMuS/medieval | CC BY 4.0. The card lists no page id or line order: check whether lines can be regrouped by page before use |
| A herbal or species catalogue | Entry-per-plant lists (e.g. Linnaeus, *Species plantarum*; a Latin *Herbarius*) | 2, 6, 7: the text type that beats the Voynich on edge coupling | Biodiversity Heritage Library or Latin text archives; source to pick | Rozanova & Temerev's Linnaeus control: .322 bits edge information |
| Timm & Schinner generator source | Java, configurable | 2, 4, 6 with fresh seeds and settings | github.com/TorstenTimm/SelfCitationTextgenerator | MIT. Running downloaded code needs your approval; the on-disk output may be enough |
| Rozanova & Temerev replication scripts | Reference implementations of edge order, separator classes and quire bootstrap | Gap 3, item 2 cross-check | Named in arXiv:2608.17096 (`reproduce_edge_order.py` and others); location not checked | Read before reuse |

### 4.3 Suggested panel order

1. In Voynich lines, all items: Bible (Latin, Italian, German, plus Hebrew and Greek with final forms), Pliny, Dioscorides, Apicius, *Liber iuratus*, chant, Timm (re-cut), Naibbe, period ciphers.
2. In their own lines, items 4, 5, 6, 8: Dante, *Regimen*, hymns, Timm (native lines), Gaskell gibberish, Menota.
3. Report per item: the Voynich's rank and the share of panel texts the rule calls positive, split by "no plaintext", "plaintext, no cipher", "cipher".

## 5. Sources

### Read

"Full" means the whole text was read; otherwise the sections named. Two PLOS ONE articles were read through a page fetch that summarized the methods; they are marked "summary".

| Source | URL | Read |
|---|---|---|
| Sproat 2010, "Ancient symbols, computational linguistics, and the reviewing practices of the general science journals", *Computational Linguistics* 36(3) | https://aclanthology.org/J10-3012.pdf | Full |
| Gaskell & Bowern 2022, "Gibberish after all?", Voynich 2022, CEUR 3313 | https://ceur-ws.org/Vol-3313/paper4.pdf | Full |
| Bowern & Gaskell 2022, "Enciphered after all?", CEUR 3313 | https://ceur-ws.org/Vol-3313/paper6.pdf | Abstract, method list |
| Zattera 2022, "A new transliteration alphabet ...", CEUR 3313 | https://ceur-ws.org/Vol-3313/paper10.pdf | Abstract, section 2 |
| Feaster 2022, "Rightward and downward grapheme distributions", CEUR 3313 | https://ceur-ws.org/Vol-3313/paper12.pdf | Introduction, section 5 |
| Zandbergen 2022, "Transliteration of the Voynich MS text" (keynote), CEUR 3313 | https://ceur-ws.org/Vol-3313/keynote1.pdf | Sections 1–3, 5 |
| Davis 2022, "Voynich paleography" (keynote), CEUR 3313 | https://ceur-ws.org/Vol-3313/keynote2.pdf | Sections 1–3 |
| Rozanova & Temerev 2026, "A glyph is not a letter, a token is not a word, a space is not a space", arXiv:2608.17096 | https://arxiv.org/abs/2608.17096 | Abstract, sections 1, 2.4, 2.10, 3.2, 3.3 |
| Montemurro & Zanette 2013, "Keywords and co-occurrence patterns in the Voynich manuscript", *PLOS ONE* 8(6) | https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0066344 | Summary |
| Amancio et al. 2013, "Probing the statistical properties of unknown texts", *PLOS ONE* 8(7) | https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0067310 | Summary (equations lost in extraction) |
| Matlach, Janečková & Dostál 2022, "The Voynich manuscript: symbol roles revisited", *PLOS ONE* 17(1) | https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0260948 | Summary |
| Lindemann & Bowern 2020, "Character entropy in modern and historical texts", arXiv:2010.14697 | https://arxiv.org/abs/2010.14697 | Abstract, sections 3.1, 3.3 |
| Timm 2014, "How the Voynich manuscript was created", arXiv:1407.6639 | https://arxiv.org/abs/1407.6639 | Sections 3, 5, parts of 6 |
| Reddy & Knight 2011, "What we know about the Voynich manuscript", LaTeCH | https://aclanthology.org/W11-1511.pdf | Sections 6–9 |
| Knight, Nair, Rathod & Yamada 2006, "Unsupervised analysis for decipherment problems" | https://aclanthology.org/P06-2065.pdf | Sections 1–3, 6, 9 |
| Ravi & Knight 2008, "Attacking decipherment problems optimally with low-order n-gram models" | https://aclanthology.org/D08-1085.pdf | Abstract, introduction |
| Ravi & Knight 2011, "Bayesian inference for Zodiac and other homophonic ciphers" | https://aclanthology.org/P11-1025.pdf | Abstract |
| Hauer & Kondrak 2016, "Decoding anagrammed texts written in an unknown language and script", *TACL* 4 | https://aclanthology.org/Q16-1006.pdf | Abstract, sections 1, 5, 6 |
| Gerlach, Font-Clos & Altmann 2016, "Similarity of symbol frequency distributions with heavy tails", arXiv:1510.00277 | https://arxiv.org/abs/1510.00277 | Abstract |
| Altmann, Pierrehumbert & Motter 2009, "Beyond word frequency", arXiv:0901.2349 | https://arxiv.org/abs/0901.2349 | Abstract |
| Gelman & Loken 2013, "The garden of forking paths" | http://www.stat.columbia.edu/~gelman/research/unpublished/p_hacking.pdf | Sections 1, 4.3–4.4 |
| Dwork et al. 2015, "Preserving statistical validity in adaptive data analysis", arXiv:1411.2664 | https://arxiv.org/abs/1411.2664 | Abstract, introduction |
| Benjamini & Hochberg 1995, "Controlling the false discovery rate", *JRSS B* 57(1) | https://www.stat.purdue.edu/~doerge/BIOINFORM.D/FALL06/Benjamini%20and%20Y%20FDR.pdf | Summary, section 1 |
| Timm & Schinner, SelfCitationTextgenerator repository | https://github.com/TorstenTimm/SelfCitationTextgenerator | README, file list, license |
| Gaskell, voynich repository | https://github.com/danielgaskell/voynich | README, file list |
| Yale Voynich-public repository | https://github.com/chirila/Voynich-public | File list; two diplomatic texts sampled |
| CATMuS Medieval dataset card | https://huggingface.co/datasets/CATMuS/medieval | Card (summary) |

### Not read

| Source | Why | Known through |
|---|---|---|
| Sproat 2014, "A statistical comparison of written language and nonlinguistic symbol systems", *Language* 90(2) | Paywall | Abstract and supplement description in search results |
| Rao et al. 2009, *Science* 324 | Paywall | Sproat 2010 |
| Lee, Jonathan & Ziman 2010, *Proc. R. Soc. A* | Publisher refused | Sproat 2010 |
| Bowern & Lindemann 2021, *Annual Review of Linguistics* 7 | Paywall | Cited by STRUCTURE.md and Gaskell & Bowern 2022 |
| Timm & Schinner 2020, *Cryptologia* 44(1) | Paywall | Timm 2014; generator repository; Rozanova & Temerev 2026 |
| Greshko 2025, "The Naibbe cipher", *Cryptologia* | Paywall | Secondary coverage in search results; the archive's Naibbe tables |
| Davis 2020, "How many glyphs and how many scribes?", *Manuscript Studies* 5(1) | Not fetched | Davis 2022 keynote |
| Smith & Ponzi 2019, "Glyph combinations across word breaks", *Cryptologia* 43(6) | Paywall | Feaster 2022 |
| Currier 1976 | Not fetched | Reddy & Knight 2011; Feaster 2022; Rozanova & Temerev 2026 |
| Parisel 2026a | Not located | Rozanova & Temerev 2026 |
| Stolfi 2000 (word grammar) | Not fetched | Zattera 2022; Rozanova & Temerev 2026 |
| Lancaster et al. 2018, "Surrogate data for hypothesis testing of physical systems", *Physics Reports* 748 | Repository server did not answer | Search result abstract |
| Künsch 1989 (block bootstrap); Efron & Tibshirani 1993; Benjamini & Yekutieli 2001 | Not fetched | General knowledge only; not relied on |
