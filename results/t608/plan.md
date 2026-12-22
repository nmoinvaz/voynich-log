## T608: a few short words written straight onto the next (plan, fixed before generating)

Issue #224. Written and committed before any T608 text was generated.

This is not a blind design. The habit was chosen after T598 and T602 showed that joins at random break word types
first, and after T599 listed the commonest parts of joined label words. The scribes, plaintext and target are reused.
Only the join condition and the verdict seeds are new.

### Hypothesis (the scribe's process)

When the scribe has just written one of the few very short words he writes all the time, he sometimes writes the next
word of the line straight onto it. Such joins start with a part that recurs, so they should raise split share at 4,000
words with fewer new types per joined one-off than joins at random, keeping types near the manuscript's.

Alternative: the eligible words are too rare in this pair's text to make enough joins, or the joins still add types
before split share reaches half the manuscript's.

### Can the evidence go both ways?

Yes. A cell is refuted or not by two numbers that the habit moves in ways earlier runs do not fix: how much split share
and how many types each join of this kind adds.

### The habit

- The scribes are T595's, code unchanged: A is T535's six-table scribe (k 6), B is T581's four-table scribe (k 4).
- The count is per section, over the words the scribe writes, in reading order from the section's first word. A word is
  what his tables give him, before any joining, so a joined pair counts as its two words.
- A word is short if it has at most 2 glyphs as T448 tokenizes them (`ch`, `sh`, `cth` and the like are one glyph).
- After writing a word he adds it to the count. The eligible set is then the J short words with the highest counts so
  far, the word just written included. Ties go to the word first written earlier. No minimum count: while fewer than J
  short words have been written, all of them are in the set.
- If the word just written is in the set and another word follows on the line, then with chance j that word is written
  straight on. Never across a line end. The test is on the single word just written, also when it was itself joined to
  the one before, so chains can occur.
- Random stream: `random.Random(f"join 608 {section} {seed}")`, one uniform draw per adjacent pair of words on a line,
  in reading order, eligible or not; join if eligible and draw < j. At one J, the joins at a lower j are therefore a
  subset of those at a higher one. The scribes' own streams are untouched.
- Applied to the finished lines of the scribe. No glyph or line break depends on where the spaces fall (widths count
  glyphs), and the count reads only words already written, so this equals doing it at the desk.
- The join function is T598's `drop` with the eligibility test added. `split_back` and `boundaries` are imported.

### The reader

As in T598: each joined word carries the lengths of its pieces, the text is cut there and T595's reader runs on it.
The cut text is asserted equal to the scribe's own, so reader accuracy does not depend on J or j.

### Grid, seeds, cell rule

- J {3, 6, 10} x j {.1, .2, .4}, both sections. j 0 on the same texts is a reference and is never chosen.
- Fit seeds 480-482. Verdict seeds 1020-1024, at the chosen cell of each section. Nothing is refitted.
- A cell's value is the median over its three fit seeds. Split share at 4,000 words is T592's (median of 20 random page
  draws, `Random(592)`). Voynich values: T592's split share, and T595's types and singletons.
- **Eligible cell**: all three seeds write a text and median types per 10k are within 10% of the section's Voynich.
- **Chosen**: per section, the eligible cell with the smallest |split - Voynich| / Voynich at 4,000 words. Ties: smaller
  j, then smaller J.
- **No eligible cell** in a section: the cell with the smallest types error (then split error, smaller j, smaller J) is
  run on the verdict seeds for the report only. That section cannot support favored.

### Controls, run first

1. j 0, through the T608 code, reproduces `results/t595/A_seed980` and `B_seed980` (lines and layout) byte for byte.
2. The reader recovers at least 98.5% of the letters of both control texts and of every later text, and on B no spelling
   is shared between letters, no entry edge changes and no word passes its limit (A: the first two).

Any failure: control-failed. It is reported and nothing is compared with the Voynich.

### Decision rule (issue #224)

- **favored**: at the chosen cells, on the verdict seeds, in both sections: median split share at 4,000 words within 25%;
  edge and R (T448 traits, their bands) in band on at least 4 of 5 seeds; median types per 10k and median singletons
  within 10%; median traits missed of the 12, B at most 1, A at most 2.
- **refuted**: in at least one section no cell (fit medians) has both types within 10% and split share at 4,000 words
  above half the Voynich's. So one section without such a cell is enough.
- **undecided** otherwise. If both readings held, refuted.

### Reported, deciding nothing

Per cell (fit seeds) and for the chosen cells (verdict seeds), medians: split share at 1,000, 4,000, 8,000 words and
whole; `gates.py` edge excess; T448 edge MI and R with in-band counts; types per 10k; singletons; length CV; h2;
near-repeat excess; the 12 traits with per-seed miss lists in the JSON; reader accuracy. Also the share of joins whose
first part (the word after which the space was left out) is each word that was in the set when it was joined. The set
changes as the count grows, so more than J words can appear.

### Abstaining

Seeds are not replaced or added. A verdict seed that writes no text: control-failed. A fit seed that writes none makes
its cell ineligible. The grid is not extended. Anything chosen after seeing results is labeled exploratory.
