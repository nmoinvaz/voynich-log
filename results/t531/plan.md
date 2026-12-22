# T531 plan: the combined cipher scribe

Issue #147. Written and committed before any T531 text was scored.

This is not a blind design. Every part was chosen after its own runs were seen (F575, F596, F597, F598), on the
same plaintext and target.

## Hypothesis
One scribe gives all twelve T448 traits at once. He has the Latin Bible and six cipher tables on the desk and a
52-card deck in which one table's cards heavily outnumber the rest (s 2). At each new quire he copies the tables and
alters some entries (strict, r .05). He now and then runs a cipher word into the one before (f). Where only a card
would name the table, he now and then takes the spelling nearest a word he just wrote (h).

## Order of each step, per word
1. The chart: with chance q it names a table from the last glyph written, looking in this quire's tables. He obeys.
2. Card or habit: where the chart does not name the table, with chance h the habit picks the spelling nearest one of
   the last 5 words on the page, among this quire's six tables (T525 card reading). Otherwise a card names it. The
   habit coin is drawn once per word, before the chart coin.
3. The spelling is read off this quire's table, revised from the previous quire's (T522).
4. End-glyph modifier, m .25 (unchanged).
5. Fusion: with chance f the word is written onto the one before.

Code: T512's desks, T525's habit and T521's page memory, imported unchanged. One addition: the habit's list of
allowed spellings, which T521 caches by letter and deck only, is kept per quire table set.

## Settings
- r2, m .25, fixed card order, s 2 in both sections, strict r .05. q .70 (B), .50 (A).
- Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.
- `PYTHONHASHSEED=0`, `python3 -P -s -B`.

## Controls, run first, in this order
1. h 0, r 0, f .06 reproduces T509's B seed 480 (lines and layout) byte for byte.
2. r .05, h 0, f .06 reproduces T522's B seed 540.
3. h .5, r 0, f .06 reproduces T525's card B seed 560.
4. Added here, for the A path with s 2: h 0, r 0, f .15 reproduces T524's A seed 550.
5. Planted near-repeats (rate .2) in the control 1 text give an excess above 0.
6. T518's three controls of the slot-regular classifier pass.
7. The reader recovers at least 99% of the plaintext letters on every verdict text, A and B.

A failed reproduction is traced to its cause before anything else. A failed control gives control-failed.

## Grid and choice (from the issue)
- f in .06, .08, .10, .12 by h in .25, .33, .4, on B, fit seeds 480 to 482.
- Eligible: reader at 99% or more on all three seeds.
- Chosen: fewest median T448 misses; ties by the smallest distance of the median near-repeat excess from Voynich
  B's; then the smaller f, then the smaller h.
- No eligible cell: control-failed.
- Then B and held-out A at the chosen f and h, fresh verdict seeds 580 to 584.

## Rule (from the issue)
Medians of the verdict seeds. A trait matches by the T448 band against the section's Voynich text.
- Favored: B misses at most 2 and A misses at most 3, reader at 99% or more.
- Refuted: B misses 5 or more at the chosen cell.
- Otherwise undecided.

## Also reported, deciding nothing
The `gates.py` measures, split share, T518's slot-regular token and type shares, and the misses of T509 (B, seeds
480 to 484) and T524 (A and B, seeds 550 to 554) beside T531's.

## Abstaining
Seeds are not replaced or added. A seed with no unambiguous spelling writes no text: control-failed. Anything chosen
after seeing results is labeled exploratory.
