# T549 plan: score T535 on traits that never chose it, then add two glance habits

Issue #165. Written and committed before any T549 scoring run. From T548 (F617), task 1.

## Hypothesis (the scribe's process)

T535's scribe has the Latin Bible, six tables and a deck of cards on the desk. He remembers his last five words and
never looks at the line above. The new scribe also glances up:

- at a line start he avoids the opening glyph of the line above;
- mid-line he sometimes takes the spelling that repeats the first glyph of the word straight above.

## Can the evidence go both ways?

Yes. The habits may miss the bands, and every switch of table may cost coupling, near-repeats or reading.

Known risk, stated now: the Voynich's same-opening rate is .48 in A and .77 in B. The two bands (within .10) do not
overlap. One value of a, fitted on B, can pass both only if it acts more strongly on A's lines.

## The four traits and their code (imported, not edited)

| Trait | Code | Voynich A | Voynich B |
|---|---|---:|---:|
| Vertical echo: O/E at d = 0; peak = O/E(0) - mean O/E(+-2) | `t358.measure` with T357's null, `Random(358)` | 1.07, +.031 | 1.11, +.059 |
| Same opening glyph as the line above, O/E | `t325.screen` with T327's pairings, seed 20 (A), 1020 (B) | .48 | .77 |
| Line opening tied to the opening above, MI z | the same screen | 15.3 | 11.6 |
| Same word twice in a row, O/E | the same screen | .94 | .89 |

Pooled A+B echo is 1.10, z 7.1, peak +.053 (T414 interval [.028, .088]).

Generated texts have no drawing gaps, so every line counts for the echo. Lines are wrapped by the scribe, so line
counts differ from the Voynich's.

## The habits (fixed)

Both change which table the scribe takes the spelling from. Neither alters a spelling.

- **Line start, chance a.** If the word he was about to write starts with the opening glyph of the line above (same
  paragraph), then with chance a he takes instead one of the allowed spellings that does not, drawn by card weight.
  No allowed spelling qualifies: he keeps the word.
- **Mid-line, chance v.** The glyph is the first glyph of the word straight above: the word of the line above that
  covers the pen's position (T358's offsets, a space counted as one). If the word does not already start with it,
  then with chance v he takes an allowed spelling that does, drawn by card weight. None: he keeps the word.
- **Allowed** means T525's card rule: when the chart named the table (q), only that table for the first part; so
  an echo never overrides the junction chart. Bigram spellings must be unambiguous.
- Run-together continuations are left alone. A paragraph's first line has no line above.
- The habit coins have their own random stream. With a = v = 0 nothing changes.

## Controls, run first

1. The four traits, Voynich A, B (and the A+B echo), reproduce the logged values at their logged precision.
2. a = v = 0 reproduces `results/t535/B_seed610` (lines and layout) byte for byte.
3. A planted habit is found, on the saved T535 B seed 610 text:
   openings (swap half of the same-glyph line openings apart): same-opening O/E falls by at least .20;
   echo (swap in a word with the glyph above, chance .10): peak rises by at least .03.
4. The habits at full strength (a = v = 1, B seed 610) give same-opening O/E <= .20 and a higher echo peak than
   a = v = 0.
5. Shuffled texts give O/E near 1 (mean of 3 shuffles), on Voynich A and B and on saved T535 A and B seed 610:
   line order shuffled inside each paragraph: echo d = 0 and same opening in [.90, 1.10];
   word order shuffled inside each line: same word in [.85, 1.15].

A failure of 1 to 4 or 5: control-failed, and no verdict is given.

## Step 1, descriptive

Score the ten saved T535 texts (seeds 610-614) on the four traits.

## Step 2, fit and verdict

- Fit on B, seeds 480-482, grid a in {.10, .25, .40} by v in {.05, .10, .20}.
- A cell is eligible if the reader recovers at least 99% on all three seeds.
- Cells are ranked on the medians of the three seeds by: (1) fewest failed B conditions among echo peak in
  [.028, .088], same opening within .10 of .77, same word within .15 of .89, T448 misses at most 2; then (2) smallest
  |peak - .059| / .030 + |opening - .77| / .10; then (3) fewest misses; then smallest a + v.
- Verdict seeds 700-704, A and B, with the chosen (a, v). A is held out. T535 (a = v = 0) is also run on 700-704,
  descriptive.

## Decision rule (issue #165)

Medians of the five seeds, per section:

- **favored**: in both sections the echo peak is in [.028, .088], same opening is within .10 and same word within .15
  of that section's Voynich value; T448 misses are at most 2 in B and 3 in A; every verdict text is read at 99% or
  more.
- **refuted**: any trait band or miss limit fails.
- **control-failed**: a control fails, or a verdict text is read under 99%.

MI z at line starts, `gates.py`, split share and the slot classifier are reported and decide nothing.

## Abstaining

Seeds are not replaced or added. A seed with no unambiguous spelling writes no text: control-failed. Anything chosen
after seeing results is labeled exploratory.

## Settings

T535's: h .4, r .05 (strict, edge-keeping), f .08, q .70 (B) and .50 (A), s 2. Plaintext: Latin Bible, `vx.bible`,
the first 60,000 words (Genesis on); 56,000 letters used. `PYTHONHASHSEED=0`, `python3 -P -s -B`, 2 processes.
