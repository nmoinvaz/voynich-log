# T1836 plan: an ending table and a joining step for the four-table scribe

Issue #1444. Written and committed before any value it judges was computed.

This is a build task. It generates our own cipher text and decodes nothing in the manuscript. The verdict below is
about the model only.

This is not a blind design. The issue was written after T1835 showed word-pair MI leaving its band.

## Settings

T1835's harness (`scripts/t1835_scribe.py`, imported unchanged) at **4 tables** and run-together rate **f .08**.
`scripts/t1836_scribe.py` replaces two functions, the layout (`t521_nearest_spelling.place`) and the reader's line
decoder (`t504_deck_fusion.read_line`). With both steps off they must do what the originals do.

## The steps

The steps are outside the cipher tables. The tables, their revisions and the final-glyph modifier are unchanged.

**The core is the whole table spelling**, or the run-together spellings of one written word. A step adds a glyph
outside it. So no part of a letter sits in an end glyph.

- **Ending table** (arm `end`). After the core, the scribe writes one glyph drawn from `y n r l s`, each with weight
  .2. These are the final-glyph modifier's five glyphs (`t466_unfitted.F`).
- **Joining step** (arm `join`). Before the core, the scribe writes the glyph the joining chart names for the class of
  the last glyph written. A line's first word gets none.
- **Both** (arm `both`).

**The joining chart** follows T466's unfitted charts: for each class of `t461_naibbe_state.CLASSES`,
`random.Random(1836).choice` over the five glyphs that most often start a spelling of the four tables (`o e q d sh`).

| Class of the last glyph | y | n | l | r | other |
|---|---|---|---|---|---|
| First glyph written | e | sh | e | q | d |

**Strength j.** Each written word takes each step of its arm with probability j, in independent draws. Without the step
the word is left as the tables wrote it. The draws come from their own generators, so the tables' draws are unchanged.

What follows from "the last glyph written", all this plan's choices:

- The table chart (r2, followed with q) reads the same glyph as before: the last one written. That is the ending glyph
  where one was written.
- A run-together word gets one joining glyph and one ending, around all its spellings.
- The card habit compares table spellings, as before, without the added glyphs.
- The line width grows by the mean number of added glyphs, `j` per step, so lines keep about as many words.

**The reader** holds the key: tables, both charts, the ending table and j. For each written word it tries the word
with and without the first glyph and the last, weighted by j, and keeps the most probable line as before.

### The other reading of the rule

"The first glyph is set" could mean the step overwrites a glyph of the table spelling. Counted from the four tables
before this plan: of 276 codes, 138 would share their remainder with another letter of the same column with the first
glyph off, 138 with the last off, and 200 with both off. The tables cannot identify a unit from such a core, so this
plan adds glyphs.

### Expected before any value

The joining chart is fixed to one glyph per class. At j 1 the next first glyph is then a function of the last glyph,
and edge coupling is likely to overshoot the Voynich's .225 bits by a wide margin. The chart is not tuned to it.

## Grid

| Setting | Values |
|---|---|
| Arm | `join`, `end`, `both` |
| Step strength j | .5, 1.0 |
| Chart strictness q in B | .50, .70 (A at 5/7: .357, .500) |

Twelve cells.

## Data

- Layout and manuscript values: as T1835 (`ZL3b-n.txt` in REPO).
- Plaintext: Latin Bible `vx.bible`, the first 60,000 words; 56,000 letters used.

## Seeds

| Use | Seeds | Section | Cells |
|---|---|---|---|
| Positive control | 700 | B | 4 tables, q 1.0, no steps (T1835's own committed text) |
| Other controls | 690 | B | below |
| Fit | 690-692 | B | the 12 cells, T535's cell and T1835's cell |
| Held out | 700-704 | B and A | chosen cell, best cell of each arm, T535's cell, T1835's cell |

T535's cell is 6 tables at q .70 and T1835's is 4 tables at q 1.0, both without steps. No text of a stepped cell on
seeds 700 to 704 is generated before the chosen cell is committed.

## Statistics

Scored as T1834 scores them (`t1834_scribe.score_text`):

- The 12 traits of T448 and the misses against T535's bands (`scorecard.match`).
- Word types per 10,000 words, singletons, split share over the whole section, h2 (`gates.py`, `h2c`).
- Edge coupling (the T448 trait, with the `gates.py` value beside it), R, word-pair MI, near-repeats.
- Reader: share of letters the fixed key reads back.

Added by this task:

- **Glyph share of the junction** (T242): `t215_217_218.prevword` of the text, as a share of Latin's excess. Latin is
  computed as `t242_wordedge.py` does.
- **Step obedience**: share of words after a line's first whose first glyph is the chart's glyph, and share of words
  ending in one of `y n r l s`.

## Controls

Run first. A failure of 1, 2, 3 or 4 is control-failed: nothing is fitted or scored.

1. **Positive.** B seed 700 at 4 tables, q 1.0, no steps, through the new layout and reader. Every value in
   `results/t1835/heldout.json` `texts.B_n4_q100_seed700` equal, the line and layout hashes among them, and the
   Voynich B values equal.
2. **Junction measure.** Latin's excess is +.1018 bits and Voynich A and B are 27% and 18% of it, as `results/t242.md`
   says.
3. **The steps reach the text.** Arm `both`, q .50, B seed 690: at j 1 obedience is 100% on both counts; at j .5 the
   text differs from the j 1 text and from the text without steps.
4. **Negative.** A text read with a wrong key (T1834's `wrong_key`, seed 1834): under 50% of the letters. Run on the
   control 1 text and on arm `both`, j 1, q .50, seed 690.
5. **Set order.** The control 1 text and arm `both`, j .5, q .50, seed 690, under `PYTHONHASHSEED` 0 to 4. If values
   and Voynich B values are equal under all five, no value depends on set order. Otherwise every cell is reported with
   the spread.

## Choice rule (fit seeds, B only)

Per cell, medians over seeds 690 to 692.

- **Eligible**: every fit text exists and reads at 99% or more, no spelling is shared by two letters in the tables, and
  no revision changes a word edge. The reader bar is what tests that the core identifies its unit when j is below 1 and
  an added glyph may be taken for part of a spelling.
- **Pick**, among eligible cells: fewest median misses on the 12 traits.
- **Tie**: smallest summed distance outside band of word-pair MI and edge coupling. Each band is
  `max(.25 V, floor)` around the Voynich B value V, floor .01 and .02. Distance: `max(0, |x - V| - band) / V`.
- **Second tie** (this plan's choice): smallest summed `|x - V| / V` of the two.
- **Third tie** (this plan's choice): arm order `end`, `join`, `both`, then smaller j, then smaller q.

The best cell of each arm is picked the same way among that arm's eligible cells. The chosen cell is named at the end of
this file and committed with the fit grid.

## Held out

Seeds 700 to 704, B and A. Medians of five; the reader is the lowest. A takes no part in the fit. The texts of T535's
and T1835's cells must equal T1835's committed values; a difference stops the run.

## Verdict rule

On held-out B medians. The bands are those above: edge coupling .169 to .281, word-pair MI .062 to .102.

- **control-failed**: a control fails.
- **undecided**: no eligible cell, or a held-out text of the chosen cell cannot be written or reads under 99%.
- **supported**: the chosen cell has edge coupling and word-pair MI both in band, and misses no more traits than
  T1835's cell.
- **refuted**: neither the chosen cell nor any arm's best cell has both in band.
- **mixed**: anything else.

## Abstain

- No eligible cell: no choice and no held-out run. The grid is reported.
- An arm with no eligible cell has no best cell; its cells stay in the fit tables.

## Repeat

The whole run is done twice. Result files and text hashes must be byte-identical.

## Chosen cell (added after the fit, before any stepped text on seeds 700 to 704)

**Arm `join`, j .5, 4 tables, q .50.** Eight of the twelve cells are eligible. The four `end` and `both` cells at j .5
read under 99%. The choice is in `fit.json`, with every value of every cell.

| Cell | Reader, lowest | Eligible | Misses | Edge coupling | Word-pair MI | Outside band |
|---|---:|---|---:|---:|---:|---:|
| `end` j .5, q .50 | 98.8% | no | 6 | .054 | .007 | 1.17 |
| `end` j .5, q .70 | 98.9% | no | 6 | .108 | .008 | .92 |
| `end` j 1, q .50 | 99.5% | yes | 7 | .055 | .004 | 1.21 |
| `end` j 1, q .70 (best `end`) | 99.5% | yes | 7 | .109 | .004 | .96 |
| `join` j .5, q .50 (**chosen**) | 99.3% | yes | 4 | .496 | .022 | 1.44 |
| `join` j .5, q .70 | 99.3% | yes | 4 | .519 | .027 | 1.48 |
| `join` j 1, q .50 | 99.4% | yes | 4 | 1.334 | .046 | 4.85 |
| `join` j 1, q .70 | 99.4% | yes | 4 | 1.338 | .052 | 4.80 |
| `both` j .5, q .50 | 98.8% | no | 8 | .554 | .002 | 1.93 |
| `both` j .5, q .70 | 98.7% | no | 9 | .579 | .003 | 2.04 |
| `both` j 1, q .50 (best `both`) | 99.4% | yes | 8 | 1.561 | .002 | 6.41 |
| `both` j 1, q .70 | 99.5% | yes | 9 | 1.563 | .002 | 6.41 |
| T535 (6 tables, q .70, no steps) | 99.3% | | 1 | .194 | .095 | 0 |
| T1835 (4 tables, q 1.0, no steps) | 99.6% | | 1 | .203 | .112 | .12 |
| Voynich B | | | | .225 | .082 | |

The six fit texts without steps equal T1834's and T1835's committed values.
