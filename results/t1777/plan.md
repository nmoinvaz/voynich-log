# T1777 plan (issue #1383)

Does a word-level substitution solve against Latin, Italian or German fit the merged Voynich text
better than texts with no plaintext? A new test, not a recount. A decode attempt under the issue's
fixed rule; no assignment it produces is verified, and no passage is translated. No value below is
computed yet.

## Arms

| arm | plaintext units | role |
|---|---|---|
| words | the language's words | deciding |
| stems | each word merged by the Voynich rule | not deciding, added by the coordinator before this plan was frozen |

The stems merge: collapse a run of one letter to one, then drop the first and last letter if 3 or
more letters are left. It tests whether families match stems rather than whole words. Everything else
in this plan applies to both arms.

## Inputs

All under `~/Source/voynich-log/dl/` unless a path is given. SHA-256 values are recorded by every
step in its JSON output, and a change between steps stops the run.

- Voynich: `ivtff/ZL3b-n.txt`, bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc.
  Paragraph lines from `t328_gap_junction.lines` (T1768's loader), Currier A and B apart, glyph
  units `vx.glyphs`. That loader drops words with a character outside a-z.
- Merge: `runs()` and `cut(w, 9, 9)` of `scripts/t1776_explore.py` at 33bc5962. The two function
  definitions are executed from that file, not copied.
- Timm: `timm_gen/repo/executable/generate/generated_text.txt`, lines not starting with `#`.
- Naibbe: `~/Source/voynich-research/voynich_20261028/controls/generated/naibbe_ciphertext.txt`.
- Bibles: `bible/{Latin,Italian,German}.xml`, commit 44e5fca1bfb369a5da2ee23ebc6f421c88489c5c, read
  with T1768's `sentences()` (combining marks deleted; never `bible_u`).
- Solver: `solver/`, last changed at 73d38a1c, built here with `cargo build --release`.

## Language model

Two stretches of 11,000 tokens are cut from each Bible's token stream: the gate stretch starts at
token n // 2 and the development stretch at token n // 4. Both are left out of the model, everywhere.
No word pair bridges a cut.

- Alphabet of 300: the 299 commonest words of the remaining tokens (ties by spelling), plus OTHER.
- Bigram: P(b | a) = (count(a b) + 0.5) / (count(a .) + 150), pairs within a sentence.
- Unigram target q: each letter's share of the remaining tokens.

The Latin Bible has no full stops, so it is one long sentence.

## Cipher stream and solver

- Units: the 300 commonest families of the fitted lines (ties by family). Others are id -1.
- An id -1 also goes between lines, so no bigram crosses a line.
- `solve` mode, A = 300, order 2, autokey off, no groups, cribs or lattice.
- 8 restarts, each its own call with 1 restart and seed 1777 + r, r = 0..7.
- Objective: sum of bigram ln P, minus lambda x sum over letters of m ln(m / (tot x q)). The best
  restart is the one with the highest objective.
- S: mean bigram ln P (nats) over adjacent tokens of one line that both have a key. Computed in
  Python and checked against the solver's printed value on every full fit.

## Lambda, moves, temperatures

Chosen on the development stretch only, words arm, code seed 0, restarts 0..3:

- lambda in {0.5, 1, 2}
- (t0, t1) in {(3, 0.3), (10, 0.5), (30, 1)}
- moves in {5,000,000, 20,000,000}

The setting with the highest mean, over the three languages, of the recovery at the best-objective
restart wins. Ties: fewer moves, then lambda nearest 1, then lower t0. The winner is appended to this
file and committed before the gate runs, and is used unchanged for both arms and every later solve.

## Planted text

The gate stretch (development stretch for tuning), cut into the line lengths and folios of Currier
A's first 11,000 tokens.

- Code words: a glyph bigram chain, with start and end, trained on all ZL3b paragraph tokens. Word
  types are taken in order of frequency in the stretch (ties by spelling). Each draws until its code
  has 3 or more glyphs after `runs()` and its core (`runs(code)[1:-1]`) is unused.
- Token spelling: a first glyph, the core with each e or i repeated 1 to 3 times at random, then the
  code's last glyph.
- First glyph: one of the 3 commonest word-initial glyphs of ZL3b that `runs()` does not collapse.
  With chance .5 it is fixed by the previous token's last glyph (a random table per seed), else it is
  uniform. A line's first token is uniform.
- Every token must merge back to its core; the script asserts it.

So the merge removes all of the added variation, and each family is exactly one word. This is the
best case for the hypothesis: it tests the solve, not the merge. In the stems arm the stretch is
merged first, and each stem type gets a code word.

Seeds: `random.Random("1777-<language>-<arm>-<code seed>")`.

## Positive control (gate)

Code seeds 1, 2, 3 on the gate stretch, 8 restarts each. Recovery: among tokens whose true word is
one of the 299, the share whose family's key letter is that word, at the best-objective restart. A
token with no key counts as missed.

**Pass: recovery at least .40 in all 3 seeds.** A language that fails is not scored in that arm. If
all three fail in the words arm, the verdict is control-failed and the manuscript is not scored.

Reported beside it, not deciding:

- Recovery of plain rank matching (k-th family to k-th word), with no solve.
- Power forecast: the seed 1 planted text's S, full and held out, against 5 within-line shuffles of
  itself, Timm and Naibbe, under the same rules as below. It says whether a true plaintext would pass.

## Scored texts

Per passing language and per section (A, B). N is the section's token count, T Timm's.

| text | tokens | folios for the held-out split | compared with |
|---|---|---|---|
| Voynich | N | its own | Naibbe, shuffles |
| Voynich cut to the first T | T | its own | Timm |
| Timm | T | laid on the cut Voynich's folios | |
| Naibbe, first N | N | laid on the Voynich's folios | |
| shuffles 1..5 | N | the Voynich's | |

The cut is needed because Timm (10,832 tokens expected) is shorter than section B, and S depends on
length. Laying a text on folios: its own lines are kept, and given out in order to folios until each
running total reaches the Voynich's. A shuffle permutes the families within each line, seed
`"1777-shuffle-<section>-<i>"`.

- Full: the key is fitted and scored on all lines.
- Held out: the key is fitted on odd-numbered folios (recto and verso alike) and S is scored on even
  ones. The 300 families come from the odd folios.

## Decision (words arm only)

- A text's S is the highest S over its 8 restarts, full and held out alike.
- Spread of a text: highest minus lowest S over its 8 restarts.
- The Voynich beats a comparison text if its S minus that text's S is more than the larger of the two
  spreads.

| verdict | condition |
|---|---|
| supported | some language and section where the Voynich beats Timm, Naibbe and all 5 shuffles, on the full text and on the held-out half |
| refuted | in no scored language and section is the Voynich's held-out S above all 5 of its shuffles' |
| undecided | otherwise |
| control-failed | no language passes the gate |

"Beat its own shuffled lines" in the refuted row asks for no margin. Supported means a candidate only,
which needs an independent reader.

Also undecided if the two runs differ.

## Not deciding

- The stems arm, with the same tables.
- S at the best-objective restart instead of the highest S.
- Share of tokens with a key, and share of keyed tokens sent to OTHER.
- The 30 commonest families of the best words-arm language and section (largest smallest held-out
  margin), their word at the best-objective full fit, and how many of 8 restarts agree. Unverified.

## Known limits, stated now

- S includes how well a text's family frequencies fit the language's word frequencies, not only word
  order. The shuffles control for that in the Voynich; Timm and Naibbe have their own frequencies.
- OTHER can take many families, and its self-pair is likely under the model.

## Runs

Python 3.14 standard library. At most 2 solver processes at `nice -n 10`. No value depends on set
order. The control and score steps each run twice, with `PYTHONHASHSEED` 0 and 1, and the outputs
must be byte-identical.

## Chosen setting (appended after tuning, before the gate)

lambda 2, moves 20,000,000, t0 3, t1 0.3 (`tune.md`). Every setting recovered .003 or less, so the
tie rules hardly matter.

## Amendment before the gate: a lambda sweep

Added after seeing the tuning values, which are development values that judge nothing. A check of one
Italian case showed the solver beating the planted key on its own objective by sending about half the
tokens to OTHER. `scripts/t1777_sweep.py` repeats the development solves at lambda 2 to 64 and scores
the planted key beside them. No bar changes. If a larger lambda reaches recovery .40 on development
text, that is recorded here before any gate run; else the gate runs with the setting above.

Sweep result (`sweep.md`): no lambda from 2 to 64 passed recovery .011, so the gate runs with the
setting above.
