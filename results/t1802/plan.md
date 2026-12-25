# T1802 · Three-reading consensus transcription

[Issue 1410](https://github.com/nmoinvaz/voynich-log/issues/1410). Build only. No verdict on the manuscript, no decoding.
The deliverable is a transcription file kept outside the repository, four checks and counts.

## Inputs and loader

`~/Source/voynich-log/dl/ivtff/` files ZL3b-n, IT2a-n and GC2a-n, read with `scripts/t442_ivtff.py`
(first alternative of `[a:b]`, ligature braces dropped, `.`, `,`, `<->`, `<~>` separate words).
GC2a units are rendered with the pooled `GC` table of `results/t442/t442b_tables.json`, as T653 and T709 load it.
Unreadable units stay as they come (`?`, `@nnn;`). No lowercasing.

Scope: loci whose type starts with P (paragraph) or L (label), keyed by page and number. The type, section (`$I`)
and Currier language (`$L`, else `none`) come from ZL, or from the next reading that has the locus.
Glyph units: `@nnn;`, cth, ckh, cph, cfh, ch, sh, else one character. Words are parsed one at a time.

## Alignment (steps the issue leaves open are chosen here)

* A reading is present at a locus when it has at least one word there.
* **Index lines:** all present readings give the same word count. Slot i is word i of each.
* **Span lines:** otherwise. The pivot is ZL, else IT2a. Each other reading is aligned to the pivot glyph by glyph
  (unit-cost edit distance; ties prefer match or substitution, then a pivot glyph against nothing, then an insertion).
  Insertions sharing a gap share columns, left-aligned. A reading's word break may sit anywhere between the columns
  of its two neighboring glyphs. Breaks are grouped by taking them in order of latest position and placing a point
  there unless the last point already lies in the range.
* A point is a consensus cut when at least two readings break there (one if only one reading is present).
  Slots run between consensus cuts.
* A break by a single reading does not cut the slot. It is listed with the row (`inner`) with its glyph offset.

## Consensus rule

* Consensus word: the glyph string at least two readings give in the slot, ignoring their inner breaks.
  Otherwise ZL's (IT2a's if ZL has nothing there), flagged `noagree`.
* Mask: for each consensus glyph, the number of present readings with that glyph in that place.
* Space after the word: `doubtful` if any reading marks a comma there, else `all` if three readings break there,
  else `some`. The last word of a locus gets `end`. Inner breaks are `some` or `doubtful`.
  Index lines count a break for every present reading, even where the readings' glyph positions differ.
* A locus with two present readings can never be `all`.
* Each reading's spelling is kept per slot, with `.` for a break inside the slot and `+` when its word runs on.
  The three readings' word lists must be recoverable exactly from the rows.

Output: `~/Source/voynich-log/dl/t1802_consensus/consensus.tsv`, never committed.

## Controls, run and committed before the manuscript is built

Positive, bar 100% in every row. A failure stops the run as control-failed.

* Toy lines with invented words: substitution, one reading splitting, two splitting, merge, doubtful comma,
  inserted glyph, missing reading, compound glyph, unreadable unit, shifted split with equal counts.
* Plants on ZL lines (Random(1802), ZL copied three times, one change per line in one or two copies):
  200 lines each of glyph substitution, added break and removed break in one copy, and the same three in two copies.
  One copy changed: the consensus words must equal the original. Two copies changed: they must equal the changed line.
  A single added break must appear in `inner`. All word lists must be recoverable.
  Plants use a marker glyph outside the alphabet and skip joins that would form a compound glyph.

Negative: three identical ZL copies give no spelling disagreement, no `inner` break from two-copy differences,
no `noagree` flag, every mask digit 3, and every consensus line equal to ZL. A deliberately broken majority rule
(`--mutate`) must make the positive control fail.

## The four checks

1. On loci where all three readings are present with identical word lists, consensus words equal them. Bar 100%.
2. On loci where ZL and IT2a have equal word counts and equal glyph streams, the share of word indexes whose glyph
   spans are equal, computed from the readings recovered from the output. Bar at least 99.6%.
   All such loci decide. The share on loci with only a to z words (T847's condition) is reported beside it.
3. The build under PYTHONHASHSEED 0 to 4 gives byte-identical consensus and count files. Bar: all identical.
4. README and committed result files hold counts only. Bar: no locus line of text, and no word of four or more
   letters from the consensus, appears in any file under `results/t1802/` (English words that collide are listed
   by count and checked by hand).

Each check is reported as passed or failed. Nothing is abstained: a failed check marks the file not fit for use.

## Counts

By section and Currier language: loci, index and span lines, words (rows), words with any disagreement
(spelling differs or a reading has nothing, or an inner break, or a space after with fewer than three readings
or a comma), `noagree` words, spaces after words by certainty, and inner breaks by certainty.
