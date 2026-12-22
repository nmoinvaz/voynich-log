## T598: both scribes now and then leave out a space (plan, fixed before generating)

Issue #214. Written and committed before any T598 text was generated.

This is not a blind design. The habit was chosen because T595's pair builds too few one-off words out of two common
words, which is the measure it is now fitted and judged on. Only d is fitted. The verdict seeds are new.

### Hypothesis (the scribe's process)

Both men sometimes write the next word of the line without first moving the pen along. One chance d, the same for both
hands, should raise split share at matched size to the manuscript's while coupling, types and the other traits hold.

Alternative: joins between neighbors at random are mostly unique strings of the wrong kind; the d that reaches split
share breaks coupling, types, singletons or word length, or no d up to .08 reaches it.

### Can the evidence go both ways?

Yes. Split share is near a third of the manuscript's at 4,000 words and dropped spaces can only be expected to raise
it, but by how much is unknown, and each drop also removes a word boundary (edge pair) and lengthens words.

### The habit

- Existing fusion code is not used. T489's `place`, which T535 (hand 1) runs at f .08, joins the next plaintext unit to
  the word under the pen. It takes that unit on top of the line's word count, rescales the line width and leaves the
  reader to find the boundary. T581's `place` (hands 2 and 3) ignores f altogether; its joins come from the pen lifts
  inside and between table entries. So the pair stays as in T595, hand 1's f .08 included, and d is added on top.
- After each written word, with chance d, the next word of the same line follows with no space. Never across a line
  end. Each boundary is drawn on its own, so runs of three or more can occur. The line's glyphs do not change.
- Applied to the finished lines of T595's scribe. No glyph or line break in either scribe depends on where the spaces
  fall (widths count glyphs), so this equals applying it at the desk.
- Random stream: `random.Random(f"drop 598 {section} {seed}")`, one uniform draw per adjacent pair of words on a line,
  in reading order; drop if draw < d. The same draws serve every d, so the joins at a lower d are a subset of those at
  a higher one. The scribes' own streams are untouched.

### The reader

The reader splits at the true boundaries: each joined word carries the lengths of its pieces, the text is cut there
and T595's reader runs on it. The cut text is asserted equal to the scribe's own, so reader accuracy does not depend on
d. Control 2 therefore tests the scribes, not the habit.

### Fit

d in {.01, .02, .04, .08}, seeds 480-482, the same d for both sections. Per section: the median over seeds of each
text's split share at 4,000 words (T592: median of 20 random page draws, `Random(592)`). Error: |model - Voynich| /
Voynich, summed over A and B. Voynich values: T592's (A 23.7%, B 19.3%). Smallest sum wins; a tie goes to the smaller d.

### Verdict seeds

990-994, both sections, at the chosen d. Nothing is refitted.

### Controls, run first

1. d 0 reproduces `results/t595/A_seed980` and `B_seed980` (lines and layout) byte for byte.
2. The reader recovers at least 98.5% of the letters of both control texts and of every later text, and on B no spelling
   is shared between letters, no entry edge changes and no word passes its limit (A: the first two).

Any failure: control-failed. It is reported and nothing is compared with the Voynich.

### Decision rule (issue #214)

- **favored**: at the chosen d, on the verdict seeds, in both sections: median split share at 4,000 words within 25%;
  edge and R (T448 traits, their bands) in band on at least 4 of 5 seeds; median types per 10k and median singletons
  within 10%; median traits missed of the 12, B at most 1, A at most 2.
- **refuted**: at every d of the grid (fit seeds, medians) split share at 4,000 words stays below half the Voynich's in
  both sections; or, at the chosen d on the verdict seeds, either section misses edge on at least 4 of 5 seeds.
- **undecided** otherwise. If both readings held, refuted.

### Reported, deciding nothing

Per d (fit seeds) and for the chosen d (verdict seeds), both sections, medians: split share at 1,000, 4,000, 8,000
words and whole; `gates.py` edge excess; T448 edge MI and R with in-band counts; types per 10k; singletons; length CV;
h2; near-repeat excess; the 12 traits with per-seed miss lists in the JSON; reader accuracy.

### Abstaining

Seeds are not replaced or added. A seed that writes no text: control-failed. The grid is not extended for the verdict.
Anything chosen after seeing results is labeled exploratory.
