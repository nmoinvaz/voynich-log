# T1808 plan (issue #1416)

A build task: herbal, medical and recipe Latin letter models for decode runs. No verdict on the manuscript. No benchmark
cipher is solved and no manuscript text is read. Written before any judged value is computed. Steps the issue leaves open
are chosen here and marked "chosen".

## Sources

Paths are under `~/Source/voynich-log/dl/`. Editions, URLs and sha256 go to `SOURCES.md`.

| Source | Files | Held-out unit ("chapter") |
|---|---|---|
| Pliny, Naturalis Historia 28-32 (remedies from animals) | `pliny/` (Perseus) | chapter div |
| Celsus, De medicina | `t1808_corpus/celsus/` (Perseus) | chapter div |
| Apicius | `apicius/apicius1-5.shtml` (Latin Library) | roman-numbered bold heading |
| Regimen sanitatis Salernitanum | `regimen/_P*.HTM` (IntraText) | page |
| Cato, De agri cultura | `t1808_corpus/cato/` (Latin Library) | numbered paragraph |
| Columella 10-12 (gardens, herbs, kitchen recipes) | `t1808_corpus/columella/` (Latin Library) | roman-numbered bold heading; book 10 is one |
| Walahfrid Strabo, Hortulus | `t1808_corpus/walahfrid/` (la.wikisource) | section, verse blocks only |
| Macer Floridus, held out only | `t1808_corpus/macer/` (la.wikisource) | section, verse blocks only |

Excluded:

* Pliny 8-19, 20-27 and 33-37: T1806 benchmark plaintexts and T580 Pliny B (`results/t1806/gen.jsonl`,
  `results/t587/`). The issue's source list names 20-27 and its exclusion clause removes them; the exclusion wins.
* Pliny 1-7 (chosen): cosmology and geography, not the genre.
* Columella 1-9 (chosen): farm management, not herbal or recipe.
* `dl/dioscorides` is Greek. The T1805 book scans are raw OCR.

## Text

Notes, bibliography, headings in TEI, Celsus's editorial deletions (`<del>`), site navigation, wiki templates and
editors' prose are dropped. Words are lower-case letter runs, cleaned by the `clean` of `t231_naibbe_hybrid` that
`bible_letters` uses (marks stripped, j to i, k to c, w to uu). Upper-case roman numerals and words with a letter outside
a-z (Greek) are dropped.

**Spelling of u and v (chosen).** The sources disagree (Celsus writes u only). Every check is computed in two readings:
`folded` (v written u in both the domain and the Bible model and in both held-out texts, matching the scorers' j=i, v=u)
and `literal` (letters as the sources and `bible_letters` have them). Check 1 passes only if both pass.

## Split

Per source (chosen): its chapters are shuffled with `random.Random("1808-heldout-<source>")` and taken until they hold at
least a tenth of the source's letters. The rest is the training text. Macer is wholly held out.

* Herbal held-out: the held-out tenth of all sources followed by all of Macer (chosen: pooled). The tenth and Macer are
  also reported alone, deciding nothing.
* Bible held-out: `bible_letters(bib, "Latin", "head")`, the first 30,000 words, which the Bible model never trains on.
* Bible model: `lm_from(bible_letters(bib, "Latin", "tail"))`, as decode runs use it.

## Models and measure

`t420_naibbe_oracle.lm_from` at orders 3, 4 and 5 (`S.ORDER`), for both corpora. Cross-entropy is minus the mean log2
probability of each letter from position order-1 on, in bits per letter.

## Controls, run and committed first

* Positive: on Bible held-out text the Bible model must beat the domain model by at least .05 bits per letter
  (domain minus Bible >= .05), all 3 orders and both readings. It shows the measure sees a genre gap of the size the
  bar asks. A failure is control-failed: check 1 is not scored.
* Negative (chosen): a domain model trained on the training letters shuffled (`random.Random("1808-shuffle")`) must not
  beat the Bible model by .05 bits on herbal held-out text (Bible minus shuffled < .05), all cells. It shows the margin is
  not from letter shares alone. A failure is control-failed.

## Checks

1. Bible minus domain cross-entropy on herbal held-out >= .05 bits per letter at orders 3, 4, 5, both readings. Each
   order is reported passed or failed; the check passes only if all 6 cells pass.
2. T580 tune cipher (T844's `t580`, solver seed 0, `prepare` and `lattice`), domain model, `solver_obj`, 4 restarts of
   20,000 moves, `VOYNICH_INIT_NOISE=0.001`, at orders 3, 4, 5, each of the objectives current, llr, chan, both, in
   both readings (chosen: all 24 runs). Each must exit 0 and report an objective within 1e-6 (absolute, chosen) of
   `objective_forecast.terms` for the returned key and splits, with `bible_letters` swapped for the domain training text.
3. Two builds (all `.lp` tables and their JSON of alphabet, frequencies and pair counts) are byte-identical, as are
   builds under `PYTHONHASHSEED` 0 to 4. The evaluation run twice gives byte-identical output.

## Abstain

Check 1 is undecided, not passed or failed, if more than 5% of the herbal held-out text's 40-letter windows occur in the
training text, or if the pooled herbal held-out text is under 20,000 letters.

## Side report

Share of the domain corpus's 40-letter windows found in Pliny 8-19, 20-27, 33-37 (read from the public XML, never from
`dl/t1806_bench/sealed/`). Bar (chosen): under 1%. A failure marks the models not fit for benchmark decodes.

## Outputs

`scripts/t1808_lm.py` exposes `domain_letters(dl, fold)`; a decode run calls `lm_from(domain_letters(dl, fold))`.
Built tables are large and go to `dl/t1808_corpus/models/`, never committed; their sha256 are committed. No bar changes
after a value is seen.
