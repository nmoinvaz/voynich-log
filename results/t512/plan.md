# T512 plan: cipher tables revised quire by quire

Fixed before any run.

## Hypothesis (the scribe's process)

The cipher scribe has his six tables and a deck of cards on the desk. For each new quire he copies the tables and alters
some entries by one glyph, reaching for a spelling his tables already hold. He enciphers the quire from the new tables.
The reader keeps each quire's tables. The drift of the word stock then follows from the revisions, as on T503's sheet.

## Design

- B: T509's setting (chart r2, q .70, m .25, deck s 2, fusion f .06, T504's reader). Layout B is the fitting set.
- A, held out: chart r2, q .50, m .25, the Greshko deck (s 0), fusion f .06 (T489's A setting), with the same r.
  f is kept at B's value so only q and the deck differ, as fitted before.
- A new set of tables at each change of quire (`t459_hands.page_info`), each made from the one before. Quire 1 uses the
  Greshko tables.
- Revision, per column (unigram, prefix, suffix; 6 tables x 23 letters = 138 entries): round(138 r) entries, drawn
  without replacement, get a one-glyph edit of their own spelling (insert, delete or replace). A candidate must use only
  adjacent glyph pairs seen in that column of the Greshko tables, must not be empty, and must split into glyphs as built.
- Weight: the number of entries of the same column, over all six tables of the previous quire, that hold the candidate.
  If no candidate is held anywhere, a uniform draw (fallback). No candidate: the entry stays.
- Decodability: within one table and column no two letters share a spelling (a colliding candidate is not allowed). Two
  tables may share a spelling; the reader does not know the card drawn, so it keeps both readings and lets its Latin
  model choose. The scribe still rejects a two-part word whose glyphs also read as other letters or as a one-letter
  word, checked against the tables in use (the Naibbe rule). The reader has each quire's tables.
- r grid: 0.05, 0.1, 0.2, 0.4, 0.7.
- Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); the text uses 56,000 letters.

## Controls (first)

1. r = 0 reproduces T509's B texts, seeds 480-484, byte for byte; and T489's A f .06 texts, seeds 1-5.
2. Progressive tables (round(138 (1-r)^k) Greshko entries left at quire k, every new spelling unique, as T503) at the
   largest r = 0.7, B layout, seeds 480-484: the drift trait is positive (rho >= .1, p < .01) in at least 4 of 5.
3. The reader recovers at least 99% of the plaintext letters on every verdict seed.

Any failure: control-failed.

## Fit and verdict

- Fit on B: r in the grid, seeds 480-482, with r = 0 as baseline. A r is eligible if the reader recovers >= 99% on all
  three seeds and drift matches B's (T448 trait) in at least 2 of 3. Chosen: fewest median T448 misses, then lowest
  mean misses, then smallest r.
- Verdict seeds 500-504, B and held-out A, at the chosen r. A trait "matches" in a layout when it matches in at least
  3 of 5 seeds.
- **favored** if drift and near-repeats match in B and A, and B's median misses are at most 2;
- **refuted** if no r in the grid is eligible on drift with the reader at 99% or more;
- otherwise **undecided**.
- If no r is eligible, A and seeds 500-504 are not scored.

## Abstaining and labels

A grid value at which the scribe finds no unambiguous spelling in 100 tries is reported as undecodable. Anything chosen
after seeing scores is labelled exploratory.

## Determinism

`PYTHONHASHSEED=0`, `python3 -P -s -B`.

## Descriptive

`gates.py` measures, split share, the 12 T448 traits, fallback share of revisions, and entries that share a spelling
with another letter's entry on the last quire's tables.
