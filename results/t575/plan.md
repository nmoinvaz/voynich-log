# T575: B's paragraph-start jump: changed signs or a change of topic?

## Hypothesis
T556 found B's glyph mix jumps across paragraph starts (+.0132, p .0023; 281 across, 913 within
pairs) and A's does not. A 15th-century scribe in B may have started each paragraph (a star list, a
recipe, a bath) on a new subject. A new subject changes the letter mix by itself, with no sign
changed. T575 asks whether topic change alone reproduces an effect of that size.

## Strongest alternative
Topic. The signs-changed reading (T556's swap) predicts an effect above what topic breaks make in
Latin. The topic reading predicts the Voynich effect sits inside the range a Latin text with a
topic break at every paragraph gives. Register (final/second line) was handled in T556 and is not
re-tested here.

## What favors, what refutes
- Favors topic: Voynich B +.0132 inside the 5th-95th percentile range of arm (b).
- Favors swap-like: above the 95th percentile of (b), and arm (a) clean.
- Else undecided (including +.0132 below the 5th percentile of (b), or (a) not clean).
- Refutes the topic reading: +.0132 above P95 of (b) with (a) clean.

## Measure (T556's, unchanged, imported)
`t492_swaps.score` on `t492_swaps.regroup`ed text: 30-glyph windows one line apart, across a
paragraph start against inside paragraphs of 3 or more lines (line 0 skipped), JSD, labels shuffled
within a page (`t453_disk.test`, 10,000 draws, seed 453, one-sided). Effect = across minus within.
Latin text goes through the same `norm` and `MERGE` (k,y,z -> c,i,s) as T556. The Voynich B layout is
`scorecard.structure("B")` / `skeleton`, with `wrap_into` and T556's width scale
(`mean_len(latin[:20000]) / mean_len(Voynich B words)`), as in `t453_disk.latin_layout`. B pages: 82,
478 paragraphs, 22,996 tokens (paragraph median 38, max 368).

## Chapter parse
`dl/bible/Latin.xml` (CES markup): 66 `<div type='book'>`, 1,189 `<div id='b.XXX.N' type='chapter'>`,
31,211 `<seg type='verse'>`. A chapter is the text of its segs, in order. Words use the same
tokenizer as `slot_types.bible` (NFC, lowercase, runs of Unicode letters/marks), then `norm` and
`MERGE`; empty words are dropped. Check before any run: the first 60,000 words of this parse equal
`vx.bible("Latin")[:60000]` after `norm`/`MERGE`.

## Arms (20 seeds each, seed s = 0..19)
Both arms use T556's layout B: same skeleton, same scale, same 82 pages, only the word stream
changes.
- (a) Running text. Stream = the first 60,000 words, a contiguous run of 22,996 words (all B needs)
  starting at offset o_s. Seed 0 uses o = 30,000 (T556's B text exactly; its result is a reproduction
  check: 303/1209 pairs, effect +.0014, p .3255). Seeds 1-19: o_s drawn uniformly from
  0..(60,000-22,996) with `random.Random(575+s)`.
- (b) New chapter at each paragraph. Each paragraph of n tokens takes the first n words of a
  chapter drawn uniformly, without replacement, from the whole book's chapters that have at least n
  words (so a paragraph never runs into a second chapter). Paragraphs are drawn from largest to
  smallest so large ones can't run out of eligible chapters; they are then laid in page order.
  Random: `random.Random(575+s)`. The null test seed stays 453. A topic break comes from the draw: a
  random chapter of a random book follows, so this is a strong topic change (the largest this arm
  can make).
- Effect distribution per arm: the 20 effects, mean, P5, P95 (numpy-style linear interpolation),
  and the 20 p-values.

## Exploratory arm (b2), after the rule above is fixed, labeled exploratory
A weaker topic change: per page one book is drawn, and that page's paragraphs take chapter openings
from that book (without replacement, at least n words; fall back to any chapter when the book has
too few eligible, count reported). Not part of the decision rule. It shows how effect size scales
with the size of the topic change.

## Controls (run first; output kept even if they fail)
- (a) clean: p > .05 on at least 18 of 20 seeds.
- (b) strong enough: p < .05 on at least 10 of 20 seeds. If not, the topic arm is too weak to decide,
  the task stops, and the verdict is control-failed (Voynich B not compared to it).
- Seed 0 of (a) reproduces T556's no-swap B line. If not, stop and debug.
If a control fails, the Voynich is not scored against the arms.

## Voynich B (only after controls pass)
+.0132 / p .0023 from T556 (`results/t556/t556.json`), recomputed here from `structure("B")` as a
check. Then compared against (b)'s P5-P95 as above.

## Descriptive: Voynich B effect by section
`t459_hands.page_info()` section (`$I`; default path replaced as in T563). B sections: H herbal
(32 pages), S stars (23), B biological (19), T text (5), C (4). Same test on the rows of the pages of
each section (labels shuffled within page, as in the whole-B test), reported as effect and p.
Pairs of different sections can't arise (pairs stay on a page). Small sections (T, C) are shown but
are too few to read. Descriptive only; no decision rule.

## Mechanism (scribe)
A scribe who opens each paragraph on a new subject writes different words, so the first lines of the
new paragraph have a different letter mix from the last lines of the one before, with no sign
change. A scribe who also swaps signs shifts the mix further.
