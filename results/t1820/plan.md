# T1820 plan (issue #1428)

Build the targeted decode window: a job list and a scorer. Nothing runs at scale here, and no manuscript text is
decoded. Written before any value it judges. Steps the issue leaves open are chosen here and marked "chosen".

## Cells

120 manuscript cells: 10 letter models x 3 texts x 2 keys x 2 parts.

| Axis | Values |
|---|---|
| Letter model | `latin`, `herbal`, `italian`, `german`, `czech`, `french`, `spanish`, `greek`, `hebrew`, `coptic` |
| Text | `asis`, `mr`, `kt` |
| Key | `one` (`gibbs_t1801 solve`), `two` (`gibbs_t1818 two 100 3 100 100 50`) |
| Part | Currier `A`, Currier `B` |

## Loaders

* **Manuscript:** `dl/t1802_consensus/consensus.tsv`, column `consensus`, every row of the part's `language` (all
  sections, paragraphs and labels), cut into words as `t1809_decode.voynich_lines` does: at the `all` and `end`
  spaces, so `some` and `doubtful` spaces join their words (chosen). A line is a locus. Words holding a glyph outside `cth ckh cph cfh ch sh a-z` are left out. T1802's check 2 failed as written
  (99.049% against 99.6%); the issue names this file, so it is used as it stands.
* **Paragraph first lines** (chosen): loci whose line in `dl/ivtff/ZL3b-n.txt` holds `<%>`.
* **Folios** (chosen): a folio is a leaf number (`f1` covers `f1r` and `f1v`). The draw is
  `random.Random("1820-reserved").sample(folios, round(.2 * len(folios)))` over all folios of the consensus file in
  number order, one draw for both parts. `reserved.csv` lists them. They are left out of every manuscript text.
* **Texts**, applied per locus, as T381 and T469 do:
  * `asis`: the consensus glyphs.
  * `mr`: the last word of a line, if it has two or more glyphs and ends in `m`, ends in `r`.
  * `kt`: on paragraph first lines `p, f` become `k` and `cph, cfh` become `ckh`; then `mr`; then `t` becomes `k`
    and `cth` becomes `ckh`.
* **Bibles:** `dl/bible/{Latin,Italian,German,Czech,French,Spanish,Greek,Hebrew,Coptic-NT}.xml`, verses read as
  `t227_228.bible_u` reads them and cleaned with `t231_naibbe_hybrid.clean`. Chosen on top of that:
  * only words written wholly in the language's own letters are kept (a-z, Greek, Hebrew, Coptic);
  * Greek final sigma and Hebrew final forms are written as the base letter;
  * an alphabet of more than 23 letters keeps its 22 commonest, and every rarer letter is written as the 23rd.
    The T580 tables cover 23 letters.
* **Control passages** (chosen): the words from the start of Romans until they hold 56,000 letters. `herbal` takes
  its own passage from the start of Hebrews, a Latin Bible passage. No task has used either as a plaintext.
* **Training words** (chosen): the Bible's words after the first 30,000 (T1801's `tail`), without the control
  passages. Both Latin passages are left out of both Latin models.
* **`herbal`** (chosen: folded spelling, v written u, which T1808 scored best at order 3): the letter model is
  `t1808_lm.domain_letters(dl, True)`. Its lexicon and space model add the folded Latin training words to the
  herbal training chapters' words.

## Solver runs

Settings are T1811's: T0 5, 1,000 sweeps, hold 200, greedy 50, 10 swaps, alpha 1.0, p_end .5, q .5. A run is one
problem under one key. Restart `r` of a run has the seed `t1801_run.restart_seed(problem, 3, r)`. The kept restart
has the highest joint. Both keys read the same problem file, so their restarts start alike.

| Kind | Runs | Restarts each |
|---|---:|---:|
| `manuscript` | 120 (10 models x 3 texts x 2 keys x 2 parts) | 24 |
| `control` | 80 (10 models x 2 keys x 2 sizes x clean and noisy) | 24 |
| `shuffle` decoy | 120 (10 models x 3 texts x 2 keys x 2 parts) | 8 |
| `timm` decoy | 120 (same) | 8 |

**Units.** A unit of a text is a written word. A part's size is its count of readable words after the draw.

**Planted controls.** One T580 `make(.25, "B", .05, seed)` cipher per letter model, of the model's control passage,
with `t814_gen`'s unit records, and its noisy copy made by `t1806_bench.noisy` at `t1806_bench.rates`. Seed
(chosen): 1820 plus the model's place in the list above. Both keys solve the same two files.

* Non-Latin passages (chosen): each letter is relabeled to a Latin letter by frequency rank before the cipher is
  made, and the truth is mapped back. The generator has tables for Latin letters only.
* Sizes (chosen): each cipher is cut to part A's size and to part B's size before the noise, so every cell has a
  control of its own size.
* The control of key `two` has one letter per sign. It measures the power lost to the second stage, not the power
  to find shared signs; T1818 ended control-failed on those.

**Decoys.** Unit count equals the part's size.

* `shuffle`: the cell's text with its words shuffled within each line, `random.Random("1820-shuffle-<text>-<part>")`.
* `timm`: the first words of a Timm text, line by line, with the text's transform. The shipped text has 10,902
  words, fewer than part B, so the generator is run with its own jar and settings and `text.lines_to_create=2400`.
  Its paragraph first lines (chosen): none is marked, so `kt` folds no display gallows there.
* Chosen: decoys are made per text too, not only per model, key and part. A transform that merges glyphs raises the
  joint per unit by itself, so a `kt` cell needs a `kt` decoy. The `asis` rows are the issue's two decoys.

## Scorer

Per run, from the kept restart:

* **Joint per unit:** the reported joint over the number of units in the chosen splits. It is compared only between
  runs of one letter model and key.
* **Lexicon share.** A cipher word writes one or two letters, so output words come from segmenting the letter
  stream (chosen). The segmenter is an exact Viterbi search under an order-5 character model with the space as a
  symbol (backoff weight 2, as the solver's), trained on the training words. It does not see the lexicon. The share
  is, among tokens of 3 or more letters, the fraction found in the lexicon: the word types of the training words.

For a control run, the scorer also gives the share of units whose letter is the truth's.

## CPU estimate and shards

`jobs.csv` gives each run `restarts x words x rate` CPU seconds. Chosen rates: `one` 284 s per 23,000 words (the
middle of T1814's 191 to 377 s for a blind restart), `two` 1.25 times that (its second stage adds 250 sweeps).
Shards (chosen): runs are placed largest first into the lightest shard, with the fewest shards that average at most
8 CPU hours. A shard is not tied to a machine.

## Checks

The dry run uses the `latin` model and, as the manuscript's stand-in, the T580 tune cipher
(`results/t587/t580_B_units.jsonl`) cut to part B's size. Its jobs are the five kinds (`manuscript`, `control`,
noisy `control`, `shuffle`, `timm`) under both keys: 10 jobs, 2 restarts, 50 sweeps, hold 10, greedy 10, stage 2
`100 3 50 10 10`. The manuscript stand-in takes `kt` under `one` and `mr` under `two`.

**Positive controls, run and committed first.**

| Id | Check | Bar |
|---|---|---|
| P1 | The generator wrapper rebuilds the stock Latin Bible cipher at seed 900 against `results/t580/B_seed900.lines.jsonl` | byte-identical |
| P2 | The Timm jar with its shipped settings rebuilds the shipped text, lines starting `#` aside | identical |
| P3 | Lexicon share of the tune cipher's true plaintext against that of the `latin` control passage, cut to the same length | differ by at most .05 |

**Negative controls.**

| Id | Check | Bar |
|---|---|---|
| N1 | Lexicon share of the tune plaintext with its letters shuffled (`Random("1820-n1")`), against the true plaintext's (added here) | lower by more than .05 |
| N2 | Lexicon share of each of the dry run's two `timm` outputs, against the tune true plaintext's | lower |

**Build checks.**

| Id | Check | Bar |
|---|---|---|
| C1 | Each of the 10 dry-run jobs runs, is scored and gives both values | all exit 0 |
| C2 | Two builds: `jobs.csv`, `reserved.csv` and the hashes of every data file, with `PYTHONHASHSEED` 0 to 4 for all but the cipher generator, which requires 0 | byte-identical |

## Decision rule

The verdict is about the build, not about the manuscript.

* **control-failed:** P1, P2 or P3 fails. Nothing after it is scored.
* **refuted:** the scorer does not separate real text from none: N1 or N2 fails.
* **mixed:** the scorer passes and C1 or C2 fails.
* **supported:** every check passes.
* **undecided (abstain):** a check cannot be computed. A crash or a wrong value in the code is a bug: stop and report.

No bar changes after a value is seen.
