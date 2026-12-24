# T1578 plan: independent recount of T458 (F741)

Written before any count. Python standard library only. No solver call (`git log -1 --format=%h -- solver`: 3a9873c2).

## Question

Do the values in `results/t458/t458.md` (F741) follow from its stated rule when a reader who did not write T458 or T448
rebuilds the four Parisel signatures, the Gaskell-Bowern classifier and the 200- and 1,000-word samples from the two
papers alone? The question concerns the Voynich as a meaningless text: can published gibberish tests tell it from a
self-citation generator?

## Inputs

Read: `results/t458/t458.md`, the T458/T448 rows of `tasks.csv`, the F741 row of `findings.csv`, Parisel's paper
(`dl/t458_parisel/paper.txt`), the Gaskell-Bowern paper (`dl/t458_gaskell_paper/paper4.txt`). Data only: `dl/ivtff/RF1b-e.txt`
(Parisel's corpus), `dl/bible/*.xml`, `dl/timm/timm_generated_text.txt`, `dl/gaskell/gib`, `dl/gaskell/repo/results/metrics_paperv1.csv`
(published measures), `dl/gaskell/repo/data/*.zip`.
Not read before the counts are saved: `scripts/t458_*.py`, any t448 script, `vx.py`, `dl/t458_parisel/src`, `*.py` in
`dl/t458_currier_signatures` and `dl/gaskell/repo`, other `results/t458/*` files.

## Two-stage design

Stage 1 (this plan): my own conventions for every unstated step; counts saved to `results/t1578/stage1_*`.
Stage 2 (after stage 1 is saved): read T458's code for the conventions only, list each in the unstated-steps table, rerun
under T458's convention where it differs and judge the numbers under it. Stage-1 values stay in the report beside them.

## Deciding rows (what T458 logged and I test)

| Id | T458 value | Test |
|---|---|---|
| D1 | Voynich A and B with leaves held out: 4 of 4 at 200 and at 1,000 words | signature count on Voynich blocks |
| D2 | Bibles (Latin, Italian, German) against A: 3,3,3 and 3,3,3; against B: 3,4,3 (200) and 2,3,3 (1,000); 11 of 12 reach 3 or more | signature count per Bible and size |
| D3 | Self-citation 3 [3-4] against A, 4 [3-4] against B at 200; 3 [3-3] / 3 [3-4] at 1,000 | seed 19 (the archive text) only; the other nine seeds need the generator, which is not among the stated inputs |
| D4 | Signature 3 passes on the Voynich with words shuffled in each line (.526 against .577 bits in A at 1,000 words) | MI after within-line shuffle, 1,000 words |
| D5 | Longest gibberish sample has 482 words, so the classifier cannot be trained at 1,000 words | word counts of the 38 published samples |
| D6 | Published-form classifier: Voynich A .398, B .364; self-citation .443 (9 of 10 seeds gibberish); all five published Voynich rows .25-.35, DC_18 the highest gibberish | forest on the published measures; my measures on seed 19 and the Voynich |
| D7 | End-to-start at 1,000 words: Voynich 65-72%, self-citation 42-54%, Bibles 21-51% | signature 1 value |

Not deciding (exploratory, reported only if time allows): the clean-form classifier, document-length cuts, the Parisel
generator comparisons, neighboring word-length ties.

Calibration rows (gate; failure means the Voynich values are not scored): my signatures on the full A and B text against
Parisel's Table 1 (E to S 71.0% / 64.3%; MI .5856 / .4980 is a reference at his own size; Se, Ee = 3, 3 / 3, 7; R2 .863 / .805;
CV 1.45 / 1.53) and Table 2 (80.6%; q 1,762:1; iin 3,958:1; in 541:1; ir 473:1; ch 327:1; 37,016 words, 5,820 sentences).
Where the paper disagrees with itself (B: R2 .805 CV 1.53 in Table 1, .789 and 1.63 in section 5.3; E to S 64.3 against 64.1)
either value counts.

## My conventions (stage 1)

- Corpus: RF1b-e, every `<fN.n,...>` line of every locus type (variant for the word-count check: only `P*` lines). Words split on `.`; `,` removed;
  `<...>` markup dropped; `{...}` and `[a:b]` and `@NNN;` handled as the loader that ran at logging: letters inside `{...}`
  deleted, `@NNN;` kept as a rare glyph `@`; `'` removed; ambiguous `?` words dropped. Sentences are lines. Dialect from `$L=` of the page.
- Graphemes (greedy longest match): inventory fixed as {cth, ckh, cph, cfh, ch, sh, iin, in, ir, ee} plus single letters. (Tokenizer inventory STA1 is not published in the paper.)
- Sig1: share of consecutive-word pairs (inside a line) whose last grapheme is end-preferring and first is start-preferring.
  Preference: 2:1 ratio of word-final to word-initial counts (end) or the reverse (start), computed on the sample scored.
  Pass: inside [56, 86] against A, [50, 79] against B.
- Sig2: bilateral extremity. Full dialect text (calibration row): Se = graphemes with initial/(final+1) over 100, Ee = graphemes
  with final/(initial+1) over 100 (checks: q 5285/(2+1) = 1,762; iin 3958/(0+1) = 3,958); bilateral iff Se >= 1 and Ee >= 1.
  A 200-word sample cannot hold 100 occurrences, so for samples the paper's rule has no meaning (plan defect, unstated step).
  Fixed for samples: Se = graphemes with initial count >= 5 and final count 0, Ee = graphemes with final count >= 5 and
  initial count 0; bilateral iff Se >= 1 and Ee >= 1. Sensitivity to the minimum count (3, 5, 10) is reported.
- Sig3: plug-in MI in bits between last grapheme of word i and first grapheme of word i+1 (n = 1), pairs inside a line.
  Pass: at least .29 against A, at least .25 against B.
- Sig4: rank-frequency of word-initial and word-final graphemes pooled into one list of counts (initial counts plus final
  counts per grapheme); R2 of a least-squares line of log frequency on log rank, and CV (std over mean) of the counts.
  The paper gives no cut between Plateau and non-Plateau. Fixed here: non-Plateau iff CV >= 1.0. Sensitivity to the cut
  (0.8, 1.0, 1.2, 1.4) is reported. The Voynich values R2 and CV are compared with Table 1 as a calibration row.
- Samples: Bibles and self-citation: the first N words (N = 200, 1,000), words split on whitespace, lowercase, letters only,
  lines as written (Bible verses as lines; Timm text lines). Voynich: non-overlapping consecutive N-word blocks across the
  dialect's text; a block passes "leaves held out" if all words come from folios other than those of its neighbor block
  (blocks are never reused). Reported: counts per block, median and range.
- Bible: Latin, Italian, German XML, `<s>` text of the whole book list in file order, first N words.
- Hash order: every set and dict iteration is sorted; runs are repeated under PYTHONHASHSEED 0 to 4 and compared byte for byte.

## Calibration-first choice among stated variants (fixed before any count)

Where the paper leaves a measure open between a few variants, I compute every variant on the full A and B text once and
keep the one that reproduces the paper's printed value for both dialects (Table 1 and Table 2). If none or several do,
the first listed stays. This uses only the paper's printed numbers, never T458's.

- Sig3 order n in {1, 2, 3} (last n graphemes of the word, first n of the next; shorter words give all): target .5856 (A), .4980 (B);
  Table 3's .230 (whole text, n = 1) is a second check. Default n = 1.
- Sig4 distribution in {pooled, start only, end only}: target R2 .863 / CV 1.45 (A), .805 / CV 1.53 or .789 / 1.63 (B). Default pooled.
- Corpus in {all loci with `?` words dropped, all loci with `?` words kept, `P*` loci only}: target 37,016 words and 5,820 sentences. Default first.
- `<->` and `<~>` in {removed without a split, replaced by a word break}: same target. Default removed without a split.

## Tolerances (fixed now)

- Integer counts (tokens, lines, words, signature counts out of 4 for a fixed deterministic sample): exact.
- Percentages and bits printed to a fixed number of digits (E to S, MI, R2, CV, shares): exact to the last printed digit
  of the T458 or Parisel value for the calibration rows; a calibration miss is reported, not a refutation, since the paper
  leaves the tokenizer unstated.
- Draw-based values (anything from random blocks, shuffles, or a forest): match if the difference is within
  4 sqrt(SE_t^2 + SE_o^2) + half of the last printed digit. SE_o from my own draws (20 shuffles or 20 windows); SE_t from
  T458's draw count once its code is read (stage 2); until then SE_t = SE_o. Where a share sits at 0 or 1 or at 1/(draws+1)
  in either run, SE from the pooled value sqrt(pbar(1-pbar)/n), pbar = (hits_t + hits_o + 1)/(n_t + n_o + 2).
- A signature count that is an integer out of 4 from my random windows: T458's count matches if it lies inside the range of
  my 20 windows and equals my median to within 1.
- Forest vote share: SE = sqrt(p(1-p)/ntree) per run, ntree 500 (randomForest default, to be confirmed in stage 2), plus
  the spread over my 20 feature-draw repeats; tolerance as for draws.
- Gate outcomes (control passed or failed) are judged by the same draw rule, not as exact, where one draw decides them.

## Verdict rule

- supported: every deciding row matches and the gate outcomes and the call follow.
- refuted: any deciding row fails, with a concrete case (file:line in `checks.csv`).
- undecided: a deciding check cannot run. A row that cannot run is listed as such and does not count as a failure.
- If only my tokenizer or features differ from the paper's own calibration (gate fail), the signature rows are `undecided`,
  not refuted, until stage 2 reruns under T458's convention.
- D3 for nine of ten seeds and the exploratory rows are `cannot run` by construction (generator not an allowed input).
- Which rows decide: D1, D2, D3 (seed 19), D4, D5, D6, D7. Rows are judged one by one; the call "tests cannot discriminate"
  follows if D1-D3 hold (generator 3-4, Voynich 4, Bibles 3+) at both sizes and D6 holds.

## Labels

Anything chosen after seeing results is exploratory.

## Amendments (dated by order of work; all made after the full-text signature calibration and before any block or Bible score)

1. Calibration miss. The full-text signature calibration missed Parisel's Table 1 and 2 values (tokenizer unstated). Two
   further variants (10 chunk means; shape start only/end only) were also run on A and B and none matched to the printed
   digit. By the rule above, Voynich, Bible and self-citation signature counts are not scored in stage 1; they are scored in
   stage 2 under T458's convention, after its code is read for conventions.
2. Classifier gate for my own measures (fixed now, before my measures are computed on any text). I compute the 42 measures of
   Table 1 for the 5 published Voynich and the 38 published gibberish texts, 40 random contiguous 200-word excerpts each,
   mean per text, and compare with `metrics_paperv1.csv` per text with the 4 SE rule (SE_t = SE_o = my SE across the 40
   excerpts, plus half the last printed digit). A measure counts as reproduced if at least 41 of the 43 texts pass. The forest
   on my measures uses only reproduced measures, trained on the published rows restricted to them; the published-form forest
   (all 42) is run on the published rows only. A reduced-feature result is exploratory and cannot support or refute D6 on its
   own; the published-rows result (D6, first half) can.
3. Published-rows forest: ntree 500, mtry 6, bootstrap, ten forest seeds; D6's "all five published Voynich rows .25-.35" is
   judged on the mean over the ten seeds per row with tolerance 4 SE of the ten seed means plus .005; "DC_18 highest
   gibberish sample" is judged on out-of-bag shares in all ten seeds.

4. Stage 2 (after `stage1_*.json` and `stage1_saved.sha256` were written, 15:10 UTC; then T458's `t458_signatures.py`,
   `t458_features.py`, `t458_classifier.py`, `t458_selfcite.py` (lines 520-559 only) and `t434_load.py` were read, in full except
   where noted, for conventions). Stage-2 values come from my own scripts `t1578_sig2.py`, `t1578_cls.py`, with those conventions.
   Judged under that convention; stage-1 values stay in the report beside them.
   - Signature counts, shares of end-to-start and information in bits for a fixed deterministic text and window rule:
     exact to the printed digit (counts out of 4 exact). The shuffle-null column is draw-based (3 shuffles, my SE from 3 draws
     is not informative); only deterministic columns decide.
   - The ten self-citation texts are read from `results/t1063/replay/selfcite_seed*.lines.jsonl` (another task's saved output of
     the T458 generator port). I score them with my own code. The generator itself is not recounted: only the first 1,199 of
     seed 19's lines can be checked against the archive text.
   - Classifier: features under the reviewed code's draw convention (100 draws, wrapped whole-line draws of at least 200 words),
     same gate as amendment 2 but at 100 draws; the classifier is scored only if at least 38 of 42 measures reproduce (the
     reviewed task's own bar). Forest: 5,000 trees, mtry 6, trained on the 74 meaningful and 38 gibberish published rows.
     Score = share of trees voting meaningful. Five repeats of the 100-draw table (draw seeds 1578 + 1000 r), mean over
     repeats is my value; SD across repeats gives SE_o = SD/sqrt(5); SE_t = SD (a single run). Tolerance on a value:
     4 sqrt(SE_t^2 + SE_o^2) + .0005 (pooled SD over texts for medians and ranges); a call "below .5" matches if my value and
     the target are on the same side, or the gap to .5 is within that tolerance.
   - D7 shares and D1-D3 counts are deterministic here; the exploratory single-piece values (.209, .234, .281 bits; .087 net)
     are exact to the printed digit.
   - Paper-literal criteria (Table 1 constants, no size-matched reference) are scored as a sensitivity only.
