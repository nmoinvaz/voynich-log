# T815 plan: label cribs for a verbose Latin word code

Revised before any solve. No Voynich page has been decoded for this task. Only archived reports and issue summaries have been read.

## What earlier tests found

- **T229:** ordinary substitution, period homophones, nulls and nomenclators raised conditional glyph entropy to 3.3–4.3 bits, against the Voynich's 2.1–2.3. The first plan's one-glyph-per-letter system was therefore excluded in advance and is withdrawn.
- **T390:** exact astrolabe-name fits assigned 41 letters in ZL against a null mean of 28.8 (`p=.0125`), but only 35 in IT2a against 29.9 (`p=.1646`). The required `p<=.0025` in both was not met; verdict undecided. Forced label assignments were not readings.
- **T382:** the German planted control failed: best fit -2.363 against the shuffled best -2.346. The Latin control passed, but this did not establish a manuscript reading.
- **T393:** the exploratory Latin f116v rerun found every crib's best window worse than in word-shuffled copies (`p=.19–.99`). That placement search was refuted; it did not test verbose label groups.
- **T587:** with true T580 units the solver recovered 0.990 of letters; blind MDL units gave 0.132, and a 100-word crib gave 0.359. A new test must therefore use labels to improve the units, not repeat a blind word-halves solve.

## Claim and scope

The drawing labels and paragraph text share a **T580-style verbose Latin code**. T580's four tables, quire chart r2, plaintext-unit inventory, glyph-group spellings and U/P/S/B roles are frozen structure; their plaintext assignments are the unknown key. Each table/role/glyph group has one plaintext letter or letter pair. A plaintext unit may have several groups, but two units cannot share one spelling within a table and role.

A whole one-letter entry is U, a prefix or suffix half of a two-letter entry is P or S, and an unsplit two-letter entry is B. Groups are short, normally 2–4 glyphs, with one-glyph halves retained where T580 has them. A written word contains at most three T580 half-units. This includes the third-unit cases absent from the clean one/two-unit Naibbe tests. Plaintext spaces are not enciphered; cipher word breaks are pen lifts, not assumed plaintext word breaks. Latin is normalized with `j -> i` and `v -> u`.

The same table-specific key and quire chart cover Currier A and B. A name crib must align exactly to the cipher groups and plaintext units; it supplies known key entries without supplying the running-text segmentation.

This differs from T814 (#417), which fits a Naibbe-style table model without external cribs. T815 tests the T580 third-unit family and uses plant and star names to fix group letters and bootstrap segmentation. It does not test non-Latin plaintext, other name lists, arbitrary glyph strings outside the frozen inventory, or a different key for A and B.

Page heads are not assumed to be plant names: T373 refuted their expected recurrence, and their referents are too uncertain for the primary crib set. The f116v phrases are not rerun because T393 already refuted that homophonic placement search.

The strongest alternative is that flexible name assignments and free letter fits produce language-like output from generated or shuffled text. A label-only fit is not evidence for the claim.

## Data and frozen cribs

Primary input is ZL3b-n; IT2a-n is an independent transcription arm. Paragraph text supplies running language. Label loci supply cribs. Later-hand comments supply only candidate identifications, never plaintext letters directly.

1. **Stars:** use T390's `Ls` labels and its unmodified `star_names` extraction from the five astrolabe retes. Complete engraved names only; no new abbreviations.
2. **Plants:** use the plant-ID comments audited in T783. Only literal names printed in the comment are candidates. In particular, f27r supplies Asarum, not Arum. Each unambiguous label on a commented fitting page may pair with a printed genus or species name. Printed spelling alternatives remain separate candidates. A plant name may recur on several pages.
3. Preserve cipher label word breaks because the three-half-unit cap applies within each written word. Drop spaces inside a candidate name. Pair a label and name only when at least one alignment in the frozen group inventory consumes both exactly and obeys the cap and role rules. Allow no edit-distance substitutions, inferred abbreviations, or manually added names.
4. Drop labels with unresolved bracketed alternatives, unreadable glyphs, or glyphs outside the frozen inventory. In running text, an unresolved or unparseable word becomes unknown and breaks the letter-model context; plaintext never resolves a transcription choice. The IT2a arm uses the same ZL-derived group inventory, so IT-only glyph readings remain unknown rather than being mapped by hand.
5. A label is used at most once. A star identity is used at most once per page, as in T390. Plant identities have no uniqueness constraint beyond the label constraint.

Before any solve, write `groups.json`, `cribs_ZL3b.json`, `cribs_IT2a.json`, `holdout.json`, and `inputs.sha256`. Freeze every table, group, role, alignment, locus, candidate string, source, exclusion, and page assignment. Any later change is a new exploratory arm, not a repair of the primary test.

## Holdout

Hold out every complete folio whose integer folio number is `1 mod 4`, including every recto, verso, and foldout panel. Fit on all other folios. This keeps both sides of a leaf together and prevents a label on one side from leaking into evaluation of the other.

The partition is made from folio metadata alone. `holdout.json` lists the A and B pages before fitting. If it contains fewer than 10 pages with paragraph text in either Currier language, stop as holdout-inadequate and ask the coordinator before changing the rule.

No held-out label, comment, or paragraph token participates in crib selection, key fitting, model selection, compatibility tuning, or threshold tuning. Both transcription keys and all rules are committed before either holdout is decoded. There is one primary holdout evaluation; a failure does not move the holdout.

## Compatibility gate before any solve

Generate the Pliny controls below without annealing. Use T580's fixed `x=.25`, `p_h=.05` scribe in both A and B; there is no tuning grid. Compare every generated section × seed cell with the fitting-folio reference in each Currier language, against both ZL3b and IT2a.

Conditional entropy is T229's `dist` H2 in bits per glyph, including the `_` word boundary. Word-length distributions use glyph counts, with lengths 15 and above pooled for total variation. Report per-cell values in `compatibility.md` and `compatibility.json`.

| Compatibility test, required in every A/B cell | Gate |
|---|---:|
| Absolute generated minus Voynich H2 difference | <= 0.20 bits |
| First Wasserstein distance of word lengths | <= 0.50 glyph |
| Total variation distance of word-length histograms | <= 0.10 |

Every one of the three seeds must pass every gate in both sections and against both transcription references. Otherwise the verdict is **system-incompatible**: commit the failed gate and stop without annealing or Voynich decoding. No parameter is changed after seeing this gate.

## Language model and fitting procedure

Use the existing order-5 backoff letter model (`NLM` in `t347_design_sweep.py`), trained on Latin Bible letters with `j=i`, `v=u` and spaces removed. Pliny NH 20–27 is reserved for positive-control plaintext and independent Latin-reference scoring, not language-model training.

The fitting pipeline is fixed as follows:

1. For every eligible label/name pair, enumerate legal group alignments with dynamic programming, beam 256. Order alignments by fewer plaintext units, then lexicographic frozen group IDs.
2. Run 300 randomized greedy crib passes. Each adds the compatible label/name/alignment that covers the most plaintext letters, subject to the shared key and uniqueness rules. Select the greatest crib-letter total; ties go to more labels, then lexicographic candidate and alignment IDs. Require at least 8 labels on 6 fitting folios and 20 distinct group types, otherwise the arm is undecided for insufficient crib coverage.
3. Initialize each fitting paragraph word with its legal parse having the fewest half-units. Ties go to greater total fitting-corpus group frequency, then lexicographic group IDs.
4. Run three alternating solves. Each supplies the current units to `solve_rust`, with token identity `(table, role, group)`, fixed crib letters, paired-letter groups as in T347, no autokey, order 5, letter-frequency penalty 1.0, `VOYNICH_INIT_NOISE=0.001`, and 1,000,000 moves × 128 restarts. Iteration seeds are 815, 816, 817 for every real and control arm.
5. After each of the first two solves, resegment every fitting word by Viterbi over its legal parses, beam 256, using the current decoded-letter model score. Unknown letters cost `log(A)`. The third solve supplies the frozen key and fitting parse; no best-of-truth choice is allowed.
6. Decode unknown or unparseable material as unknown. Do not improve accuracy or language scores by dropping positions.

For final output only, restore plaintext spaces by Viterbi segmentation of each decoded paragraph under a separate order-5 Bible model trained with spaces. Maximum plaintext word length is 20 letters; unknowns force breaks. There is no lexicon bonus or manual correction.

Fit ZL3b and IT2a independently but with identical rules. Commit `frozen_ZL3b.json` and `frozen_IT2a.json`, including selected cribs and alignments, all three iterations, complete keys, solver output, code commit, input hashes, and settings, before decoding either holdout. On holdout pages, only the frozen Viterbi parse and plaintext-space segmentation run; there is no further annealing.

## Positive control: must pass before any Voynich decode

Build the claimed cipher from Pliny NH 20–27, using three fixed generation seeds (8150, 8151, 8152). For each seed:

- Randomly permute plaintext-unit assignments within compatible T580 table roles. Preserve the group inventory, pair structure, quire chart and scribe mechanics.
- Encipher continuous Pliny text with the unmodified T580 plaintext unitizer and fixed scribe, at Currier A's and B's running-text sizes and page layouts.
- Plant true enciphered star and plant names at a random 80% of eligible fitting crib loci. Leave 20% with decoy candidates only, modeling unsupported editorial IDs. Recompute candidate pairs and alignments by the primary rule from the same name sources, retain all matching decoys, and give the solver no knowledge of the true pairing or segmentation.
- Keep the real holdout partition and score only non-crib running letters on the control holdouts.

First apply the compatibility gate. Then run the complete selection, segmentation and three-solve procedure on all six section × generation-seed cells. Align each control cipher word's decoded units to its true units without edit shifting; missing, extra and unknown letters are incorrect. The control passes only if non-crib letter accuracy is at least 0.80 in every cell and the six-cell median is at least 0.90. Report crib-pair, crib-alignment and word-segmentation accuracy too, but letter recovery decides.

Commit the generated-control hashes, truth, compatibility results, selected cribs, keys, per-cell accuracy, and `controls.md` before any Voynich page is decoded. A failed or partial control is **control-failed**; it is not retuned against the Voynich.

## Negative controls

Use the same frozen candidate-generation rules, fitting budget, and evaluation code.

1. **Within-page exchange:** 100 fixed shuffles per transcription. Shuffle paragraph words within each page, independently in fitting and held-out pages. Keep labels and their candidate comments anchored so the control differs only in running-word order.
2. **Timm:** all 20 texts in `results/t795/texts`, in their archived seed order. Pour each generated word stream into the ZL or IT page shapes, including pseudo-label slots. Apply the same plant and star candidate lists to those pseudo-labels. The generated text supplies no true name pairing.

The real holdout must have lower cross-entropy than every shuffle and every Timm control in the same transcription. A negative arm that cannot fit a key counts as no reading and has CE `+infinity` for this comparison only. A negative control that itself meets the absolute Latin tests below is a false-reading control failure and blocks a reading claim.

## Evaluation and decision rule

Evaluation uses only paragraph text on held-out folios. Labels, comments, crib tokens, and every n-gram touching them are absent from the score.

Report these measures for both transcriptions and every control:

- **Cross-entropy (CE):** mean negative log probability per character under the spaced Bible order-5 model after the frozen word segmentation. An unknown output letter costs `log(A)` and resets context. An unparseable cipher word contributes one unknown per EVA glyph. Unknown positions remain in the denominator.
- **Lexicon coverage:** share of decoded word tokens found in the normalized Latin Bible + Pliny NH 20–27 lexicon. Words containing an unknown glyph do not match.
- **Running-order advantage:** mean CE of 100 within-page shuffles of the decoded words minus CE in the decoded order. It must be at least 0.10 nat per character. This distinguishes running language from a word list.
- **Latin-reference gap:** decoded CE minus the median CE of 100 Pliny NH 20–27 samples matched to the holdout's character count. The samples are drawn with fixed seed 8155.

A **quantitative reading candidate** must satisfy every condition in both ZL3b and IT2a:

| Test | Required result |
|---|---|
| Compatibility | every A/B cell passes H2 and both word-length gates |
| Positive control | every cell >= 0.80 accuracy; median >= 0.90 |
| Shuffle comparison | real CE below all 100 shuffles |
| Timm comparison | real CE below all 20 generated-text controls |
| Latin-reference gap | at most +0.25 nat per character |
| Lexicon coverage | at least 0.60 of word tokens |
| Running-order advantage | at least 0.10 nat per character |
| Negative false-reading check | no negative meets the absolute Latin tests |

A candidate becomes a **reading** only after an actual independent reader, blind to the key and control scores, judges at least two held-out pages to be grammatical running Latin rather than isolated words. Without that review the result remains a quantitative candidate, not an established reading. The coordinator decides how to obtain the review.

With passing controls and adequate crib coverage:

- **Refuted for this system and crib set:** real CE is at or above the median of either negative family in either transcription.
- **Undecided:** real CE beats both medians but the full candidate rule is not met, the transcriptions disagree, or coverage is below the predeclared gate.
- **System-incompatible:** the Pliny cipher misses the H2 or word-length gate. Stop before any solve.
- **Control-failed:** the planted control misses its accuracy rule or a negative control produces a reading-quality false alarm. No Voynich decoding follows a failed planted control.

A negative result excludes only this shared T580-style verbose Latin key and these exact name sources and alignments. It does not exclude other languages, ciphers, group inventories, or cribs.

## Execution and records

Write only `scripts/t815_*` and `results/t815/`. Reuse T390's names and label locations, T580's unmodified generator and table structure, T347's model and Rust interface, T229's entropy definition, and the archived T795 texts without editing them.

Planned outputs are `groups.json`, `cribs_*.json`, `holdout.json`, `compatibility.*`, `controls.md`, `frozen_*.json`, per-arm JSONL records, `report.md`, and `sources.md` for any new public-domain download. Every attempted arm, failed solve, control failure, and exploratory deviation is reported.

Run at most 2 worker processes at `nice -n 10`, with `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, and `VECLIB_MAXIMUM_THREADS=1`. Start long phases under `systemd-run --user` and wait with `wait-arriba`. Commit and push at each milestone: this plan, frozen inputs, compatibility gate, positive control, frozen real keys, and final report. Post hourly progress and the closing summary on issue #418; leave the issue open.
