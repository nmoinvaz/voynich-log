# T1806 plan (issue #1414)

Build a sealed blind-decode benchmark. A build task: no verdict on the manuscript, no decoder run, no decoding of the manuscript.
Written before any benchmark value is computed. Steps the issue leaves open are chosen here and marked "chosen".

## Ciphers

| Name | Source of the cipher | Plaintext | Scribe seed |
|---|---|---|---:|
| fresh1 | T580 generator `make(.25, "B", .05, seed)` | Pliny NH books 8-11, first 56,000 letters | 1806 |
| fresh2 | same | Pliny NH books 12-19, first 56,000 letters | 1807 |
| fresh3 | same | Pliny NH books 33-37, first 56,000 letters | 1808 |
| t535 | `results/t587/t535_B_units.jsonl` | Latin Bible (public) | 610 |
| pliny | `results/t814/units/t580_pliny_B.jsonl` | Pliny NH 20-27 (public) | 900 |

* Plaintext source chosen: `dl/pliny/phi0978.phi001.perseus-lat2.xml`, cleaned and cut into units exactly as T814 does it
  (`t814_gen.pliny_books`, `t536_other_plaintexts.cipher_letters` and `units`). T535, T580 and T844 used the Latin Bible
  and Pliny 20-27, and T844's letter model is the Latin Bible.
* The generators run unchanged; only the plaintext unit list is swapped, as T814 does. One process per cipher,
  `PYTHONHASHSEED=0` (the generator asserts it).
* Every cipher is its first 23,000 words (chosen: T587's cut, so `acc` matches the stored states). Lines are kept.
* Data goes to `dl/t1806_bench/`, never committed: `cipher/<name>.txt` and `cipher/<name>_noisy.txt` (one cipher line per
  file line, words separated by spaces) and `sealed/<name>.units.jsonl`, `sealed/<name>.plain.txt`.
  `results/t1806/sealed.csv` holds only the sha256 of each fresh plaintext; `hashes.csv` holds the file hashes.

## Positive control, run and committed first

The plaintext swap must reproduce two stored texts byte for byte: the Latin Bible at seed 900 against
`results/t580/B_seed900.lines.jsonl`, and Pliny 20-27 at seed 900 against `results/t814/units/t580_pliny_B.jsonl`.
Bar: both identical. A failure is control-failed: nothing is built.

Each fresh cipher must also pass T580's own soundness test (reader recovery at least `E.BAR`, no shared spelling,
no edge changed, no word over the cap). A failure stops the run; seeds are not changed.

Plaintext freshness: the share of each fresh plaintext's 40-letter windows found in Pliny 20-27's first 56,000 letters or
in the Latin Bible. Bar (chosen): under 1% for each.

## Noise

Rates come from `dl/t1802_consensus/consensus.tsv`, reading only the columns `language`, `space` and `inner`.
Chosen: Currier B rows (the ciphers copy B), paragraphs and labels. They must equal the `all,B` row of
`results/t1802/counts.csv`.

Each rate is a count divided by the number of B word slots:

* `p_some`: spaces marked `some` (missing in some reading).
* `p_doubtful`: spaces marked `doubtful`.
* `p_inner`: one-reading inner breaks, `some` and `doubtful` together.

Applied to a cipher with `random.Random("1806-noise-<name>")`, in line and word order:

* With chance `p_inner`, a word of two or more glyphs (`cth ckh cph cfh ch sh` are one glyph) gets one extra space at a
  uniformly drawn glyph boundary.
* With chance `p_some + p_doubtful`, the space after a word that is not last on its line is removed.
  Chosen: every `some` and every `doubtful` draw removes the space, so the copy is the hardest of the readings.

The glyphs of every line are unchanged; only spaces move.

## Output format a decoder writes

One file per target, `<target>.guess.jsonl`, where the target is a cipher name with or without `_noisy`.
Line i of the guess is line i of the cipher: a JSON array of `[glyphs, letter]` pairs. The glyph strings, joined, must
equal the cipher line with its spaces removed. `letter` is one lower-case letter, or `""` for no reading.
The units partition the line, so a decoder may move or ignore the cipher's spaces.

## Scores (`scripts/t1806_score.py`)

Both are against the clean cipher's true words, also for a noisy target.

* Word split: a true word is right when the guess has a unit at exactly the span of each of its true units
  (the guess's units inside the word are then exactly the true ones). Score: right words over true words.
* Letters (T587's scoring): a unit's letter counts only where its word's split is right and the letter is the true one,
  with j=i and v=u. Accuracy: hits over all true units.

## The four checks

1. The true plaintext (units from `sealed/`, letters read from `<name>.plain.txt`) scores 1.0 on both scores on each of
   the 5 clean ciphers. Bar: exactly 1.0. Reported beside it: the same on the noisy targets, and two wrong guesses
   (plaintext shifted by one letter; every word one unit) that must score below 1.0.
2. A guess with the true splits and letters drawn at random from the Latin Bible tail's letter frequencies (j=i, v=u)
   scores at chance, p = sum over letters of q(letter) x f(letter), q the drawing and f the true frequencies.
   Seeds `random.Random("1806-chance-<name>-K")`, K = 0 to 4. Bar (chosen): every one of the 25 within 4 standard
   errors, sqrt(p(1-p)/n). Reported beside it without a bar: the same draw with each cipher word as one unit.
3. Every `results/objective_forecast/states/*.json` (untracked, in the main checkout; names and sha256 are recorded) is
   rebuilt from its `K` and `choice` with T844's `prepare`, `lattice` and `final`, written in the guess format and scored.
   Bar: letter accuracy within 1e-9 of the saved `acc`, every file. `split_match` is compared and reported.
4. Two full builds give byte-identical clean ciphers and noisy copies. Bar: all 10 files.

Check 3 and the scores also run under `PYTHONHASHSEED` 0 to 4; the outputs must be identical.
Each check is reported passed or failed. A failed check marks the benchmark not fit for use. No bar changes after a value
is seen.

## Limits known in advance

* The scripts are committed, so a fresh plaintext can be rebuilt from them. The seal is a rule: whoever builds a decoder
  must not open `sealed/`, run the generation for the fresh ciphers, or put Pliny books 8-19 or 33-37 in a language model.
* All five ciphers share the T580/T535 tables.
