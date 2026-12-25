# T1809 plan: a decode harness from solver to benchmark guesses and page readings

[Issue 1417](https://github.com/nmoinvaz/voynich-log/issues/1417). Build only. No verdict on the manuscript, no
manuscript solve, no sealed target solved. Written before any value it judges.

## Interfaces

`scripts/t1809_decode.py` runs `solver_obj` on one of two inputs.

| Input | Read | Written |
|---|---|---|
| `bench` | `DL/t1806_bench/cipher/<target>.txt`, never `sealed/` | `<out>/<target>.guess.jsonl` in T1806's format |
| `voynich` | `DL/t1802_consensus/consensus.tsv`, one section and Currier language | `DL/t1809_readings/<name>.jsonl`, one line per locus, never committed |

Arguments, with defaults (T844's frozen search and T587's letter model):

| Argument | Values | Default |
|---|---|---|
| `--objective` | current, llr, chan, both | current |
| `--lm` | bible, domain-folded, domain-literal | bible |
| `--order` | letter model order | 5 |
| `--restarts`, `--moves` | solver budget | 128, 500000 |
| `--temper` | `R SWAP SPACING`, or none | 8 10000 1.5 |
| `--joint` | share of joint moves | none |
| `--seed` | solver and segmenter seed | 0 |

The solve path is T844's: glyph words, T423's mdl segmenter seeded `587-<text>-seg-mdl-<seed>`, T610's `fit_stream`,
T618's lattice, T1800's `with_tail` and `run`, solver seed `587-<text>-mdl-<seed>`. `<text>` is the benchmark target
with `_noisy` removed, or `voy-<section>-<language>`. Start-key noise .001. A unit with no id (seen under 5 times)
reads `""`.

`--splits FILE` pins the word splits to those of a unit record file (check 1 only): the lattice then has one candidate
per word type and the solver assigns letters alone.

## Voynich loader (choices the issue leaves open)

* Rows of the consensus with the section and Currier language asked, all locus types, in file order.
* Words are cut only where the row's `space` is `all` or `end`. A `some` or `doubtful` space joins the two words.
  A locus read by two transcriptions can never have `all`, so it is cut only at its end.
* Glyphs: `@nnn;`, cth, ckh, cph, cfh, ch, sh, else one character.
* A joined word holding any glyph outside a-z (or the named compounds) is unreadable. It is kept in the reading with
  `""` for each glyph, left out of segmentation, and marked unknown (-1) in the stream, so no letter window crosses it.
* A consensus word that is empty adds no glyphs. A joined word with no glyphs is dropped.
* The reading file holds `{"locus", "words": [[[glyphs, letter], ...], ...]}` per locus, and a `.meta.json` beside it
  holds the arguments, the solver's SHA-256 and the reported objective. No times, so reruns match byte for byte.

## Controls, run and committed first

A failure stops the run as control-failed.

| Control | Pass |
|---|---|
| positive: toy consensus of invented words (all four space kinds, an unreadable glyph, an empty word, another section) | loader output equals the hand-written words and counts |
| positive: toy guess and truth through `t1806_score.py` | 1.0 and 1.0 |
| negative: the toy loader cut at `doubtful` and `some` too | output differs from the hand-written words |
| negative: the toy guess with its letters rotated by one | accuracy below 1.0 |

## The four checks

Truth for checks 1 and 2 comes from the committed unit records (`results/t587/t580_B_units.jsonl`,
`results/t587/t535_B_units.jsonl`, `results/t814/units/t580_pliny_B.jsonl`), cut to 23,000 words as T1806 cuts them
and written to a scratch data folder for `t1806_score.py`. The t535 and pliny scratch truth files must have the
SHA-256 that `results/t1806/hashes.csv` records for the sealed ones. `sealed/` is not opened.

1. T580 tune cipher, true splits pinned, Bible model order 5, `current`, 4 restarts x 1,000,000 moves, no temper,
   seed 0. Pass: `t1806_score.py`'s `acc` on the written guess equals T610's `score` `acc_all` on the same key and
   stream to 1e-9, and `split` is 1.0. Negative: the guess with each line's letters rotated by one unit differs from
   that `acc` by more than .01.
2. Targets t535 and pliny, each clean and noisy. The harness reads the cipher, and its guess writer is given the true
   units. Pass: `acc` 1.0 and `split` 1.0 on all four. Negative: the letters shifted by one unit score `acc` below .2.
3. Herbal, Currier B. Pass, all exact against the `herbal,B` row of `results/t1802/counts.csv`: consensus words
   read, spaces after them by kind (all, some, doubtful, line end). Also: words in the built stream equal
   all + line end minus dropped empty words, and the stream's glyphs in order equal the consensus's. Unit, type and
   unreadable counts are reported and decide nothing. The manuscript is segmented but not solved.
4. Each case run twice with seed 0, at 4 restarts x 20,000 moves with temper 8 10000 1.5: (a) t535 clean, bible,
   `current`; (b) pliny noisy, domain-folded, `both`; (c) the Voynich path on a scratch consensus made from the first
   300 lines of the t535 cipher (our own cipher, not the manuscript). The second run uses `PYTHONHASHSEED` 0 to 4,
   one run each for (a). Pass: every output file byte-identical to the first. Negative: seed 1 gives different bytes.

Each check is reported as passed or failed. The harness is fit for use only if all four pass. Nothing is abstained.
A bar is never changed after its value is seen.
