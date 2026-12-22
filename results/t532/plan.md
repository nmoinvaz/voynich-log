# T532 plan: tables with several spellings per letter, chosen by habit

Issue #148. Written and committed before any T532 text was made or scored. Report only.

Not a blind design: set up after T525 (F598).

## The scribe
His desk holds the six Naibbe tables. Each cell (table, role, letter) now lists k spellings, the archive's
first. Chart, card, modifier and run-together habit are as before and name the table as before. Only then
does he pick among the spellings in the cell.

## Premises checked before any run
- T461 draws no codes (it uses Greshko's tables). "Drawn as T461 draws codes" cannot be followed. The draw
  below reuses T512's glyph grammar (the adjacent pairs found in existing codes).
- The archive's 414 labels spell 356 distinct glyph strings; 48 strings already stand for two or more
  letters or roles. "No shared code" is applied to every new spelling: it is a string no other cell holds.
  The archive's own sharing stays.

## Code budget (counted before the draw)
- Per length: strings over the archive's glyph set (all), strings allowed by each role's grammar, and by
  each table and role's grammar, against the number of codes of that length.
- One-glyph codes: the glyph set bounds their number. Where a length has no unused string, the new
  spelling takes the nearest length that has one, longer first.

## Draw of the new spellings
- Once, seed 532, used by every text and both sections. k 2 is the first two of k 3.
- Grammar: the same table and role's codes, so a table keeps its own way of starting and ending words. If
  that grammar has no unused string at any length, the role's grammar.
- Length: that of the archive's code in the cell, else the nearest as above.
- Among unused strings of that length, drawn in proportion to the product of the grammar's pair counts.
- k 3 is reported only if every cell gets two new strings.

## Choosing a spelling
- With probability h the habit: among the k spellings of the single letter, or the k x k spellings of the
  pair, the word fewest glyph changes from one of his last 5 words. Ties: the more recent word, then the
  earlier spelling in the cell.
- Otherwise uniform among the same.
- A pair must pass the Naibbe word check against all spellings (not a single-letter spelling, no other
  pair of cells spells it). If none does, he draws new cards.
- Spelling draws and the h coin have their own generators, so k 1 leaves every other draw unchanged.

## Reader
T504's reader, holding all k spellings of every cell and knowing each is chosen 1 time in k. He does not
know h.

## Settings
- B: r2, q .70, m .25, fixed card order, s 2, f .06 (T509), seeds 480-482.
- A, held out: r2, q .50, s 0, f .06 (T489), seeds 480-482.
- Plaintext: the first 56,000 letters of `vx.bible("Latin")` (the first 60,000 words, Genesis on).
- Cells: k in 1, 2, 3 by h in 0, .25, .5. At k 1 the habit has no choice (T525), so only h 0 is made.

## Controls, run first
1. k 1, h 0 reproduces T509's B texts (seeds 480-484) and T489's A texts (seeds 1-5) byte for byte.
2. T521's planted near-repeats (rate .2) in T509's B texts give an excess above 0 on all five seeds.
3. T518's slot shares are reproduced for the Voynich and T509's B texts.
4. Reader on every cell, both layouts, all seeds: 99% or more. Run before any cell is scored.

Controls 1-3 failing gives control-failed and nothing is scored. A cell and layout with any seed under 99%
is not scored (abstain).

## Measures
Medians of three seeds: near-repeat excess; `gates.py` edge excess, singletons, H1, h2; split share;
T518's slot-regular token and type shares; the 12 T448 traits.

## Decision (from the issue)
No favored or refuted verdict. A cell whose median B T448 misses is at most 3 is listed as an open lead
for a registered test; otherwise nothing is filed. The k 1 baseline missed 3 in T525 (F598), so a lead by
misses alone need not beat one spelling per letter; the near-repeat and edge gaps are listed beside it.

## Best cell (for saved texts)
Among k 2 and 3 cells scored in both layouts: fewest median B misses, then B near-repeat excess closest to
the Voynich's, then smaller k, then smaller h.

## Limits
One draw of the new spellings. Three seeds. Anything chosen after seeing results is labeled exploratory.

## Amendment, 2026-12-21, before any cell was scored against the Voynich
Made after drawing the tables and reading test texts (B, seed 480, h 0: recovery and glyphs per word only).
Under the order above (table grammar at every length, then role grammar), 198 of 414 second spellings and
305 of 414 third spellings came out longer than the archive's code, which would change word length as much
as the choice. The order is now length first, with one more source: for the archive's length the table
grammar, then the role grammar, then the grammar of all the archive's codes; only then the next nearest
length, in the same order. Glyphs per word is added to the measures.
