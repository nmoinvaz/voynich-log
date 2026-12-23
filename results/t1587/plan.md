# T1587: recount of T631 (#1190)

Written before any count. Sources read: T631's README.md, plan.md, t631.md, end.md and
diagnosis.md; the T375 corrected tables; T611's plan.md, README.md and t611.md; T616's plan.md and
t616.md (opening part); the tasks.csv rows T631, T616, T611, T375, T1587, T1163 and T796 (first
lines); findings rows of those tasks. No script of T631, T616, T611 or T375, and no import of
theirs, has been opened.

## What is counted

- Line-end control, per transcription: matched line-final words, centered excess of final `m`,
  and its z over 500 position shuffles within each head, `Random(375)`.
- Later lines, per transcription: ch openings and changed openings under the 30% plant and with no
  plant; y openings and mid-line y-words in matched remainder lengths, matched and unmatched;
  hit shares and weighted reference; exact tail p and Bonferroni p; y and ch excess z
  (500 draws, `Random(631)`); the gate and the call.
- The diagnosis split: opening y-words that were already y (no match after any glyph, match after
  ch) and changed ch words (the same two counts).

## Parse steps

Data: ZL3b-n.txt and IT2a-n.txt in ~/Source/voynich-log/dl/ivtff (same bytes as the copies in
voynich-research/voynich_20261028/data).

1. Pages with `$L=A` or `$L=B`. Lines with locus type P (any of P0, P1, Pb, Pc, Pr, Pt).
2. A line starts a paragraph if it holds `<%>` and ends one if it holds `<$>`.
3. `<->` and `<~>` are drawing gaps. Other `<...>` tags and comments are dropped.
4. `[a:b]` reads `a`. Braces and apostrophes are dropped, their letters kept. A second pass deletes
   braced letters instead (the older loader). Both are reported.
5. `.` and `,` are spaces. Letters are lowercased.
6. A word with any character outside a-z (`?`, `@n;`) is unreadable: it keeps its place in the
   line and is left out of every count.
7. Glyphs: cth, ckh, cph, cfh, ch, sh, else one letter. Words under two glyphs are left out.
8. Line starts: drop each page's first P line and every paragraph-start line. The first word of a
   remaining line is `line`; a word just after a gap is `gap`; every other word is `in`.
9. Line ends: the last word of a line that does not end a paragraph is `line`; the last word of a
   paragraph-end line is left out; a word just before a gap is `gap`; every other word is `in`.
10. Remainder: the word without its first glyph (head: without its last).

## Shuffles and pairing

- A shuffle permutes position labels among all words (`line`, `gap`, `in`) sharing a remainder.
  Groups are taken in order of first appearance, words in manuscript order.
- Matched edge words: `line` words whose remainder also occurs `in`. X(g) is the number of them
  starting (or ending) with g minus the number expected from the `in` words of the same remainder.
  The excess is (observed X - mean X over the draws) / observed matched words, and z is
  (observed X - mean) / SD. Each draw matches its own labels again.
- Plant: shuffle with `Random(6310)`; then in manuscript order each `line` word starting `ch`
  becomes `y` + remainder if `Random(6311).random() < 0.3`. No plant: the same shuffle only.
- Pairing, hits, strata, weights, exact tail and Bonferroni count (every first glyph but y) as in
  T631's plan.md. ch passes if its gap is positive, corrected p < .01, y z >= 5 and ch z <= -5.

## Tolerances (fixed now)

- Exact (file counts that no draw touches: matched line-final words, changes with no plant) match
  exactly. Shares and ratios from exact arithmetic match to the last printed digit.
- Draw-based values: |T631 - recount| <= 4 * sqrt(SE_t^2 + SE_o^2) + half the last printed digit.
  - Values set by the one plant shuffle and plant draw (ch openings, changed openings, strata
    counts, hit shares, references, diagnosis counts): T631 ran one draw of each, so SE_t = SE_o =
    the SD of that value over 2,000 other seed pairs (shuffle 100000+k, plant 200000+k).
  - Shuffle z over n = 500 draws: SE = sqrt(1/n + z^2 / (2n)) on each side.
  - Excess, centered on the draw mean: SE = SD of X / sqrt(500) / matched words on each side.
  - Exact tail and adjusted p depend on the plant draw: SE from the same 2,000 seed pairs. If a
    share or p sits at 0 or 1 in either run and is itself counted over draws, SE is taken from the
    pooled value, sqrt(pbar(1-pbar)/n), pbar = (hits_t + hits_o + 1)/(n_t + n_o + 2).
- Draw counts are replaced by the ones T631's code ran, if reading it shows they differ. The
  formulas do not change.
- Gates (end control passes, ch fails the pairing in each transcription, no start scored) are
  judged by the same tolerances: a gate decided by one draw fails only if the recount's outcome
  differs beyond them. The share of the 2,000 seed pairs giving each gate outcome is reported.

## Deciding rows and verdict

Deciding: every number in F707, T631's README.md, t631.md, end.md and diagnosis.md about the
manuscript or the plant, and the statements they rest on (gap negative with and without the plant;
all-changed-as-hits still below the reference; most changed words match ch; about a third of the
already-y openings match nothing; the shuffle keeps each remainder's opening and mid-line counts),
the two gates and the call. Not deciding: statements about T631's own reruns, T412a and T1163.

supported: every deciding row passes and the gate outcomes and call follow. refuted: a deciding row
fails, with the case. undecided: a check cannot run.

Steps T631 leaves unstated are judged under its code's convention, read after the blind counts are
pushed, and listed in unstated.csv.

Changed before any count: the first version of this file defined the excess against the pooled
expectation and called it exact. T375's table text says expected from in-line use, centered on the
null.
