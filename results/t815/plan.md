# T815 plan: label cribs under one homophonic Latin key

Fixed before any solve. No Voynich page has been decoded for this task. Only archived reports and issue summaries have been read.

## Claim and scope

The drawing labels and paragraph text use one shared key: each unambiguous EVA glyph unit stands for one Latin letter, each glyph has only one plaintext letter, and a letter may have several glyphs. The same key covers Currier A and B. Names are normalized with `j -> i` and `v -> u`; spaces inside a multiword label or name are dropped.

This is deliberately narrower than the current Naibbe-style model. It avoids that model's known blind-segmentation failure. It also tests a prediction left open by earlier work: T390 fitted star labels without establishing a reading, and T382/T393 fitted later-hand phrases without reading other text. Here, independent plant and star cribs must produce a key that reads untouched running text.

The strongest alternative is that flexible name assignments fit meaningless or generated labels by chance. A label-only fit is not evidence for the claim.

This task does not test non-Latin plaintext, other name lists, verbose or table ciphers, or a different key for A and B. Page heads are not assumed to be plant names: T373 refuted their expected recurrence, and their referents are too uncertain for the primary crib set. The f116v phrases are not rerun under this same homophonic system because T393 already refuted that placement search.

## Data and frozen cribs

Primary input is ZL3b-n; IT2a-n is an independent transcription arm. Paragraph text supplies running language. Label loci supply cribs. Later-hand comments supply only candidate identifications, never plaintext letters directly.

1. **Stars:** use T390's `Ls` labels and its unmodified `star_names` extraction from the five astrolabe retes. Complete engraved names only; no new abbreviations.
2. **Plants:** use the plant-ID comments audited in T783. Only literal names printed in the comment are candidates. In particular, f27r supplies Asarum, not Arum. Each unambiguous label on a commented fitting page may pair with a printed genus or species name. Printed spelling alternatives remain separate candidates. A plant name may recur on several pages.
3. Join the words of one label as T390 does. Pair only a label and candidate name with equal normalized lengths. Allow no edit-distance substitutions, inferred abbreviations, or manually added names.
4. Drop labels with unresolved bracketed alternatives or unreadable glyphs. In running text, unresolved tokens become unknown and break the letter-model context; plaintext never resolves a transcription choice.
5. A label is used at most once. A star identity is used at most once per page, as in T390. Plant identities have no uniqueness constraint beyond the label constraint.

Before any Voynich solve, write `cribs_ZL3b.json`, `cribs_IT2a.json`, `holdout.json`, and `inputs.sha256`. These files freeze every locus, candidate string, source, exclusion, and page assignment. Any later change is a new exploratory arm, not a repair of the primary test.

## Holdout

Hold out every complete folio whose integer folio number is `1 mod 4`, including every recto, verso, and foldout panel. Fit on all other folios. This keeps both sides of a leaf together and prevents a label on one side from leaking into evaluation of the other.

The partition is made from folio metadata alone. `holdout.json` lists the A and B pages before fitting. If it contains fewer than 10 pages with paragraph text in either Currier language, stop as holdout-inadequate and ask the coordinator before changing the rule.

No held-out label, comment, or paragraph token participates in crib selection, key fitting, model selection, or threshold tuning. Both transcription keys and all rules are committed before either holdout is decoded. There is one primary holdout evaluation; a failure does not move the holdout.

## Language model and fitting procedure

Use the existing order-5 backoff letter model (`NLM` in `t347_design_sweep.py`), trained on the Latin Bible with normalized letters and spaces retained. Pliny NH 20–27 is reserved for positive-control plaintext and independent Latin-reference scoring, not language-model training.

The fitting pipeline is:

1. Generate 300 randomized greedy crib assignments with T390's compatibility rule. Each pass maximizes covered crib letters, then covered labels. Keep each pass's best assignment.
2. Score every resulting partial key on fitting paragraph text only. The score is mean order-5 log probability over fully keyed letter 5-grams. Exclude every n-gram touching a label or crib token. Unknown glyphs break context. At least 1,000 scored n-grams are required; otherwise the arm is undecided for insufficient crib coverage.
3. Select the highest scoring partial key. Ties go to more crib letters, then more labels, then lexicographic frozen candidate IDs. This choice uses fitting text only.
4. Fix those glyph-to-letter assignments in the Rust annealer through `solve_rust`. Solve the remaining glyph letters on fitting paragraph tokens, with one token per glyph, no autokey shifts, order 5, letter-frequency penalty 1.0, `VOYNICH_INIT_NOISE=0.001`, and 1,000,000 moves × 128 restarts. Solver seed 815 is fixed for every real and control arm so the comparison uses the same budget.
5. Decode unknown glyphs as unknown. Do not convert a poor or incomplete solve into a reading by dropping positions from the denominator.

Fit ZL3b and IT2a independently but with identical rules. Commit `frozen_ZL3b.json` and `frozen_IT2a.json`, including selected cribs, complete keys, solver output, code commit, input hashes, and settings, before decoding either holdout.

## Positive control: must pass before any Voynich decode

Build the claimed cipher from Pliny NH 20–27, using three fixed generation seeds (8150, 8151, 8152). For each seed:

- Generate a random many-glyphs-per-letter key over the observed EVA units.
- Encipher continuous Pliny text into the ZL page, line, and word shapes at Currier A's and Currier B's running-text sizes separately.
- Plant true enciphered star and plant names at a random 80% of eligible fitting crib loci. Leave 20% with decoy candidates only, modeling unsupported editorial IDs. Recompute candidate pairs by the primary equal-length rule from the same name sources, retain all matching decoys, and give the solver no knowledge of the true pairing.
- Keep the real holdout partition and score only non-crib running letters on the control holdouts.

Run the complete selection and solving procedure on all six section × generation-seed cells. The control passes only if non-crib letter accuracy is at least 0.80 in every cell and the six-cell median is at least 0.90. Report crib-pair accuracy too, but letter recovery decides.

Commit the generated-control hashes, truth, selected cribs, keys, per-cell accuracy, and `controls.md` before any Voynich page is decoded. A failed or partial control is **control-failed**; it is not retuned against the Voynich.

## Negative controls

Use the same frozen candidate-generation rules, fitting budget, and evaluation code.

1. **Within-page exchange:** 100 fixed shuffles per transcription. Shuffle paragraph words within each page, independently in fitting and held-out pages. Keep labels and their candidate comments anchored so the control differs only in running-word order.
2. **Timm:** all 20 texts in `results/t795/texts`, in their archived seed order. Pour each generated word stream into the ZL or IT page shapes, including pseudo-label slots. Apply the same plant and star candidate lists to those pseudo-labels. The generated text supplies no true name pairing.

The real holdout must have lower cross-entropy than every shuffle and every Timm control in the same transcription. A negative arm that cannot fit a key counts as no reading and has CE `+infinity` for this comparison only. A negative control that itself meets the absolute Latin tests below is a false-reading control failure and blocks a reading claim.

## Evaluation and decision rule

Evaluation uses only paragraph text on held-out folios. Labels, comments, crib tokens, and every n-gram touching them are absent from the score.

Report these measures for both transcriptions and every control:

- **Cross-entropy (CE):** mean negative log probability per character under the Bible-trained order-5 model, with spaces included. An unknown glyph costs `log(A)`, where `A` is the model alphabet size, and resets context. Unknown positions remain in the denominator.
- **Lexicon coverage:** share of decoded word tokens found in the normalized Latin Bible + Pliny NH 20–27 lexicon. Words containing an unknown glyph do not match.
- **Running-order advantage:** mean CE of 100 within-page shuffles of the decoded words minus CE in the decoded order. It must be at least 0.10 nat per character. This distinguishes running language from a word list.
- **Latin-reference gap:** decoded CE minus the median CE of 100 Pliny NH 20–27 samples matched to the holdout's character count. The samples are drawn with fixed seed 8155.

A **quantitative reading candidate** must satisfy every condition in both ZL3b and IT2a:

| Test | Required result |
|---|---|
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
- **Control-failed:** the planted control misses its accuracy rule or a negative control produces a reading-quality false alarm. No Voynich decoding follows a failed planted control.

A negative result excludes only one shared homophonic Latin key under these exact name sources and assignments. It does not exclude other languages, ciphers, or cribs.

## Execution and records

Write only `scripts/t815_*` and `results/t815/`. Reuse T390's name and label handling, T347's model and Rust interface, and the archived T795 texts without editing them.

Planned outputs are `cribs_*.json`, `holdout.json`, `controls.md`, `frozen_*.json`, per-arm JSONL records, `report.md`, and `sources.md` for any new public-domain download. Every attempted arm, failed solve, control failure, and exploratory deviation is reported.

Run at most 2 worker processes at `nice -n 10`, with `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, and `VECLIB_MAXIMUM_THREADS=1`. Start long phases under `systemd-run --user` and wait with `wait-arriba`. Commit and push at each milestone: this plan, frozen inputs, positive control, frozen real keys, and final report. Post hourly progress and the closing summary on issue #418; leave the issue open.
