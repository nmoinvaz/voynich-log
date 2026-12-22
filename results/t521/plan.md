# T521 plan: the scribe picks the spelling nearest the words he just wrote

Issue #137. Written and committed before any T521 run.

This is not a blind design. It was set up after T509 (F575), T512 (F586) and F544 were known.

## Hypothesis
Among the homophones a letter allows, a scribe with a habit of the pen takes the one closest to a
word he has just written. That habit makes the Voynich's near-repeats, and the text still reads back.

## The scribe
T509's scribe: the Latin Bible, the six Naibbe tables, chart r2 and the 52-card deck on the desk.
He can see the last few words on his page. When the habit takes him, he looks over the spellings
his tables give for the next letter or letter pair and writes the one that needs the fewest glyph
changes from a word just written. Otherwise the chart or the card picks the table, as before.

## Habit, fixed
- With probability h the spelling is the allowed homophone nearest the last W = 5 cipher words.
- Allowed: for one letter, the six tables' spellings; for a pair, every prefix and suffix table
  combination that passes the Naibbe word check (no unambiguous reading is lost).
- Distance: Levenshtein on glyphs, against each of the 5 words as written (after any final-glyph change).
- Ties, in order: the more recent word; the higher product of card counts; table order
  alpha, beta1, beta2, beta3, gamma1, gamma2 (prefix first, then suffix).
- The 5 words run on across lines and paragraphs and are cleared at each new page.
- The final-glyph change (m .25) and the run-together words (f .06) apply afterwards, as before.
- The coin for h comes from its own generator, so h = 0 leaves every other draw unchanged.
- Line width is set from the word lengths of the scribe without the habit, as before.

## Settings
- B: r2, q .70, m .25, fixed card order, s 2, f .06 (T509).
- A, held out: r2, q .50, Greshko deck (s 0), f .06 (T489), with the h chosen on B.
- Plaintext: the first 56,000 letters of `vx.bible("Latin")` (the first 60,000 words, Genesis on).

## Grid and choice
- h in .10, .25, .50, .75, 1.00, on B, fit seeds 480 to 482.
- Eligible: the reader recovers at least 99% on all three fit seeds.
- Chosen: the eligible h whose median near-repeat excess is closest to Voynich B's; ties take the smaller h.
  If none is eligible, the smallest h is run on the verdict seeds for the record.
- Verdict seeds: 530 to 534, fresh, for B and A.

## Reader, fixed
T504's reader, imported without change. He knows the key: deck, chart, q, m and f, not h.

## Controls, run first
1. h = 0 reproduces T509's B texts (seeds 480 to 484) byte for byte. T489's A texts (seeds 1 to 5) too.
2. The measure can see the effect: in T509's B texts, with rate .2 a word is replaced by the word
   before it with one glyph changed. Near-repeat excess must be above 0 on all five seeds.
3. The reader recovers at least 99% on every verdict seed, B and A.

A failed control gives the verdict control-failed, and nothing further is scored.

## Rule (from the issue)
Medians of seeds 530 to 534.
- Favored: near-repeat excess within 25% (relative) of Voynich in both B (+29.4%) and held-out A
  (+24.9%), with median T448 misses in B at most 3.
- Refuted: no h on the grid brings B's median near-repeat excess above 0 with the reader at 99% or more.
- Otherwise undecided.

Also reported, deciding nothing: the `gates.py` measures, split share and the T448 traits.

The near-repeat trait looks at the three words before each word on its line.

## Abstaining
Seeds are not replaced or added. Anything chosen after seeing results is labeled exploratory.
