# T582: do B's paragraphs change vocabulary like new chapters do?

## Hypothesis
T575 (F653) found B's glyph-mix jump at paragraph starts is inside what a new Latin chapter per
paragraph gives. A 15th-century scribe who opens each paragraph on a new subject (a star list, a
recipe, a bath) writes different words, not only different letters. If so, the word types of the text
just before a paragraph start overlap less with those just after it than two windows inside one
paragraph do.

## Strongest alternative
Running text with no topic change: overlap across a paragraph start equals overlap inside a
paragraph (T575 arm a). A second alternative, not testable here: a scribe changes spelling or
sign values at paragraph starts (T556) without changing the words; that also leaves word-type overlap
unchanged, so it falls under "running-like".

## Favors, refutes
- Favors topic: the Voynich B drop (Jaccard within minus Jaccard across) lies inside the P5-P95
  range of the chapter arm and outside the running arm's P5-P95 range.
- Favors running-like: inside the running arm's range and outside the chapter arm's.
- Else undecided. Fixed now, before any run: a value inside both ranges is undecided (the arms
  cannot be told apart there); the task's rule read literally would call it running-like.
- Refutes topic: a Voynich B drop at or below the running arm's P95 with the chapter arm's P5 above it.

## Measure
Windows are 40 word tokens, not one line (Voynich B lines hold about 8 tokens), so a window spans
lines and is cut at the token. "One line apart" follows T492's skeleton (`t492_swaps.pairs`), with
tokens instead of glyphs:
- within: left = last 40 tokens of paragraph lines 1..a; right = first 40 tokens of lines a+2..end;
  line a+1 is the skipped line; line 0 is never used. Paragraphs of 3 or more lines.
- across: left = last 40 tokens of the previous paragraph (its lines 1..end; both paragraphs 3 or
  more lines); right = first 40 tokens of this paragraph's lines 1..end; this paragraph's line 0 is
  the skipped line.
- A pair exists only when both windows hold 40 tokens. Value = 1 - Jaccard of the word types in the
  two windows; the test reports it as the overlap drop (Jaccard within minus Jaccard across).
- Null: `t453_disk.test` (labels shuffled within a page, one-sided), 2,000 draws, seed 453 (default).
  Words are the tuples of glyphs as laid in T575's layout (Latin through `norm` and `MERGE`).

Layout counts of eligible pairs (read off the layout before any Voynich scoring; counts only):

| Text | Across | Within |
|---|---:|---:|
| Voynich B | 58 | 180 |
| Voynich A | 13 | 48 |
| Latin arm (a) seed 0 | 57 | 223 |
| Latin arm (b) seed 0 | 54 | 223 |

40 tokens needs paragraphs of about 90 tokens for within pairs and of 40+ for both neighbors for
across pairs, so few pairs qualify. A has 13 across pairs: it cannot decide anything and is shown
descriptively only. B's power is whatever control (b) shows.

## Arms (T575's builders, imported: `t575_topic.Ctx`, `stream_a`, `stream_b`, `layout`)
Latin Bible laid in B's layout (T556's skeleton and width scale), 20 seeds s = 0..19.
- (a) running text: a contiguous run from offset 30,000 (s = 0) or `random.Random(575+s)`.
- (b) new chapter per paragraph: each paragraph takes the first n words of a distinct chapter that has
  at least n words, drawn at random (`random.Random(575+s)`).

## Controls (run first, output kept even if failed)
- (a) clean: p > .05 on at least 18 of 20 seeds.
- (b) shows a drop: p < .05 on at least 10 of 20 seeds.
- Fail either: verdict control-failed, Voynich not scored.
- Also check the chapter parse (first 60,000 words equal `vx.bible("Latin")`), as in T575.

## Voynich
B (the decision) by the rule above; A and B by section (`t459_hands.page_info`, default path as in
T563) descriptive, no rule. Sections with too few pairs of either kind are shown as counts only.
Words in Voynich are glyph tuples, so each word type is one transcribed spelling. Latin types are
inflected forms, a different vocabulary size; the rule compares the drop, not the overlap level.
Anything added after the first results is labeled exploratory.

## Mechanism
A scribe who opens a paragraph on a new subject picks up different words, so the 40 words after the
break share fewer types with the 40 before it than two windows inside a subject do.
